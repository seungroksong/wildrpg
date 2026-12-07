package com.wildrpg.quest;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.wildrpg.data.GameData;
import com.wildrpg.data.GameData.ItemReward;
import com.wildrpg.data.GameData.QuestConfig;
import com.wildrpg.data.GameData.QuestDef;
import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.data.QuestProgress;
import com.wildrpg.economy.RpgState;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.registry.ModSounds;
import com.wildrpg.util.InventoryUtil;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.Predicate;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;

/** 매일 의뢰 (기획서 6절, 13-4). 슬롯마다 풀 하나에서 뽑고, 매일 reset_hour_utc 에 갱신됩니다. */
public final class QuestService {
	public static final String KILL = "kill_entity";
	public static final String DELIVER = "deliver_item";
	public static final String MINE = "mine_block_tag";
	public static final String EXPLORE = "discover_chunks";

	private QuestService() {
	}

	public static long today() {
		return RpgState.dayIndex(GameData.quests.resetHourUtc());
	}

	/** 날짜가 바뀌었으면 새 의뢰 3개를 뽑습니다. */
	public static PlayerRpgData ensureToday(ServerPlayer player) {
		PlayerRpgData data = RpgState.get(player);
		long today = today();
		if (data.lastDailyResetDay() == today && !data.dailyQuests().isEmpty()) {
			return data;
		}
		QuestConfig cfg = GameData.quests;
		if (cfg.pools().isEmpty()) {
			return data;
		}
		List<QuestProgress> fresh = new ArrayList<>();
		List<String> pools = cfg.poolNames();
		for (int slot = 0; slot < Math.min(cfg.slots(), pools.size()); slot++) {
			pick(player, data, pools.get(slot), null).ifPresent(def -> fresh.add(progressOf(def)));
		}
		data = data.withQuests(fresh, today, false);
		RpgState.set(player, data);
		return data;
	}

	private static QuestProgress progressOf(QuestDef def) {
		return new QuestProgress(def.id(), def.titleKey(), def.required(), 0, false);
	}

	private static Optional<QuestDef> pick(ServerPlayer player, PlayerRpgData data, String pool, String exclude) {
		List<QuestDef> candidates = new ArrayList<>();
		for (QuestDef def : GameData.quests.pools().getOrDefault(pool, List.of())) {
			if (data.adventureLevel() >= def.minLevel() && !def.id().equals(exclude)) {
				candidates.add(def);
			}
		}
		if (candidates.isEmpty()) {
			return Optional.empty();
		}
		return Optional.of(candidates.get(player.getRandom().nextInt(candidates.size())));
	}

	private static String poolOfSlot(int slot) {
		List<String> pools = GameData.quests.poolNames();
		return slot >= 0 && slot < pools.size() ? pools.get(slot) : "";
	}

	// ---------- 진행도 ----------

	/** type 이 맞고 matcher 를 통과한 미완료 의뢰에 amount 만큼 진행도를 더합니다. */
	public static void progress(ServerPlayer player, String type, Predicate<String> targetMatcher, int amount) {
		PlayerRpgData data = ensureToday(player);
		List<QuestProgress> quests = data.dailyQuests();
		boolean changed = false;
		for (int slot = 0; slot < quests.size(); slot++) {
			QuestProgress q = quests.get(slot);
			if (q.claimed() || q.isDone()) {
				continue;
			}
			Optional<QuestDef> def = GameData.quests.find(q.id());
			if (def.isEmpty() || !def.get().type().equals(type) || !targetMatcher.test(def.get().target())) {
				continue;
			}
			QuestProgress next = q.withProgress(q.progress() + amount);
			data = data.withQuest(slot, next);
			changed = true;
			if (next.isDone()) {
				player.sendSystemMessage(Component.translatable("message.wildrpg.quest_ready",
						Component.translatable(q.titleKey())).withStyle(ChatFormatting.AQUA));
				RpgState.playSound(player, ModSounds.QUEST_COMPLETE, 0.6F, 1.0F);
			}
		}
		if (changed) {
			RpgState.set(player, data);
		}
	}

	// ---------- 화면 동작 ----------

	public static void open(ServerPlayer player) {
		PlayerRpgData data = ensureToday(player);
		QuestConfig cfg = GameData.quests;
		JsonObject root = new JsonObject();
		root.addProperty("reroll_cost", cfg.rerollCost());
		root.addProperty("all_clear_coins", cfg.allClearCoins());
		root.addProperty("all_clear_xp", cfg.allClearXp());
		root.addProperty("all_clear_claimed", data.allClearClaimed());
		JsonArray arr = new JsonArray();
		for (QuestProgress q : data.dailyQuests()) {
			JsonObject o = new JsonObject();
			o.addProperty("id", q.id());
			o.addProperty("title_key", q.titleKey());
			o.addProperty("progress", q.progress());
			o.addProperty("required", q.required());
			o.addProperty("claimed", q.claimed());
			GameData.quests.find(q.id()).ifPresent(def -> {
				o.addProperty("desc_key", def.descriptionKey());
				o.addProperty("icon", def.icon());
				o.addProperty("type", def.type());
				o.addProperty("reward_coins", def.rewardCoins());
				o.addProperty("reward_xp", def.rewardXp());
				if (def.type().equals(DELIVER)) {
					o.addProperty("have", InventoryUtil.count(player, InventoryUtil.item(def.target())));
				}
			});
			arr.add(o);
		}
		root.add("quests", arr);
		ModNetworking.openScreen(player, "quests", root.toString());
	}

	public static void claim(ServerPlayer player, int slot) {
		PlayerRpgData data = ensureToday(player);
		if (slot < 0 || slot >= data.dailyQuests().size()) {
			return;
		}
		QuestProgress q = data.dailyQuests().get(slot);
		Optional<QuestDef> found = GameData.quests.find(q.id());
		if (q.claimed() || found.isEmpty()) {
			return;
		}
		QuestDef def = found.get();
		if (def.type().equals(DELIVER)) {
			Item item = InventoryUtil.item(def.target());
			if (!InventoryUtil.remove(player, item, def.required())) {
				player.sendSystemMessage(Component.translatable("message.wildrpg.quest_need_items", def.required(),
						Component.translatable(item.getDescriptionId())).withStyle(ChatFormatting.RED));
				RpgState.playSound(player, ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
				return;
			}
		} else if (!q.isDone()) {
			RpgState.playSound(player, ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
			return;
		}

		RpgState.set(player, data.withQuest(slot, q.asClaimed()));
		RpgState.addCoins(player, def.rewardCoins());
		RpgState.addXp(player, def.rewardXp());
		giveItems(player, def.rewardItems());
		RpgState.playSound(player, ModSounds.QUEST_COMPLETE, 1.0F, 1.0F);
		player.sendSystemMessage(Component.translatable("message.wildrpg.quest_claimed",
				Component.translatable(def.titleKey()), def.rewardCoins()).withStyle(ChatFormatting.GREEN));

		PlayerRpgData after = RpgState.get(player);
		boolean allDone = !after.dailyQuests().isEmpty() && after.dailyQuests().stream().allMatch(QuestProgress::claimed);
		if (allDone && !after.allClearClaimed()) {
			RpgState.set(player, after.withAllClearClaimed(true));
			QuestConfig cfg = GameData.quests;
			RpgState.addCoins(player, cfg.allClearCoins());
			RpgState.addXp(player, cfg.allClearXp());
			giveItems(player, cfg.allClearItems());
			player.sendSystemMessage(Component.translatable("message.wildrpg.quest_all_clear", cfg.allClearCoins())
					.withStyle(ChatFormatting.GOLD));
		}
		open(player);
	}

	public static void reroll(ServerPlayer player, int slot) {
		PlayerRpgData data = ensureToday(player);
		if (slot < 0 || slot >= data.dailyQuests().size()) {
			return;
		}
		QuestProgress q = data.dailyQuests().get(slot);
		if (q.claimed()) {
			return;
		}
		Optional<QuestDef> next = pick(player, data, poolOfSlot(slot), q.id());
		if (next.isEmpty()) {
			return;
		}
		if (!RpgState.trySpend(player, GameData.quests.rerollCost())) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.not_enough_coins", GameData.quests.rerollCost())
					.withStyle(ChatFormatting.RED));
			return;
		}
		RpgState.set(player, RpgState.get(player).withQuest(slot, progressOf(next.get())));
		open(player);
	}

	private static void giveItems(ServerPlayer player, List<ItemReward> rewards) {
		for (ItemReward r : rewards) {
			InventoryUtil.give(player, InventoryUtil.item(r.itemId()), r.count());
		}
	}
}
