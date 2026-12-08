package com.wildrpg.collection;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.wildrpg.WildRpgMod;
import com.wildrpg.boss.BossDefs;
import com.wildrpg.data.CollectionData;
import com.wildrpg.economy.RpgState;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModAttachments.CodexData;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/**
 * 도감 (기획서 9·10절): 보스 12종 처치 기록, 바닐라 적대 몹 처치 수와 10/50/100 처치 보상, 탈것·펫·꾸미기 수집 현황.
 * B 키 또는 /rpg codex 로 엶.
 */
public final class CodexService {
	/** 몹 도감에 올리는 바닐라 적대 몹. */
	public static final List<String> MOBS = List.of(
			"zombie", "husk", "drowned", "zombie_villager", "skeleton", "stray", "bogged", "spider", "cave_spider",
			"creeper", "enderman", "witch", "slime", "phantom", "pillager", "vindicator", "evoker", "ravager",
			"blaze", "ghast", "magma_cube", "wither_skeleton", "piglin_brute", "breeze");
	public static final int[] TIERS = {10, 50, 100};
	public static final int[] TIER_COINS = {20, 80, 250};

	private CodexService() {
	}

	public static List<String> bossIds() {
		return BossDefs.ALL.stream().map(b -> b.rewardId()).distinct().toList();
	}

	public static CodexData get(ServerPlayer p) {
		return p.getAttachedOrCreate(ModAttachments.CODEX);
	}

	/** 몹(바닐라 id 경로) 또는 보스(wildrpg: id) 처치 1회 기록. */
	public static void recordKill(ServerPlayer p, String key) {
		if (bossIds().contains(key)) {
			key = WildRpgMod.id(key).toString();
		}
		CodexData d = get(p);
		Map<String, Integer> kills = new HashMap<>(d.kills());
		kills.merge(key, 1, Integer::sum);
		Map<String, String> first = d.firstKill();
		if (key.startsWith("wildrpg:") && !first.containsKey(key)) {
			first = new HashMap<>(first);
			first.put(key, LocalDate.now().toString());
		}
		p.setAttached(ModAttachments.CODEX, new CodexData(Map.copyOf(kills), Map.copyOf(first), d.claimed()));
	}

	/** 바닐라 몹 처치 기록 (WildRpgEvents 에서 엔티티 id 로 부름). */
	public static void onMobKilled(ServerPlayer p, String entityId) {
		if (entityId.startsWith("minecraft:") && MOBS.contains(entityId.substring(10))) {
			recordKill(p, entityId.substring(10));
		}
	}

	public static void open(ServerPlayer p) {
		CodexData d = get(p);
		JsonObject root = new JsonObject();
		JsonArray bosses = new JsonArray();
		int cleared = 0;
		for (String id : bossIds()) {
			String key = WildRpgMod.id(id).toString();
			JsonObject o = new JsonObject();
			o.addProperty("id", id);
			boolean done = RpgState.isBossDefeated(p, key);
			cleared += done ? 1 : 0;
			o.addProperty("done", done);
			o.addProperty("kills", d.kills().getOrDefault(key, done ? 1 : 0));
			o.addProperty("first", d.firstKill().getOrDefault(key, ""));
			bosses.add(o);
		}
		root.add("bosses", bosses);
		root.addProperty("cleared", cleared);
		JsonArray mobs = new JsonArray();
		for (String id : MOBS) {
			JsonObject o = new JsonObject();
			o.addProperty("id", id);
			int kills = d.kills().getOrDefault(id, 0);
			o.addProperty("kills", kills);
			// 다음에 받을 단계 (전부 받았으면 -1), 받을 수 있는지
			int next = -1;
			for (int t = 0; t < TIERS.length; t++) {
				if (!d.claimed().contains(id + ":" + TIERS[t])) {
					next = t;
					break;
				}
			}
			o.addProperty("next", next < 0 ? 0 : TIERS[next]);
			o.addProperty("reward", next < 0 ? 0 : TIER_COINS[next]);
			o.addProperty("claimable", next >= 0 && kills >= TIERS[next]);
			mobs.add(o);
		}
		root.add("mobs", mobs);
		CollectionData c = CollectionService.get(p);
		JsonArray tabs = new JsonArray();
		for (String tab : Collectibles.TABS) {
			JsonObject o = new JsonObject();
			o.addProperty("tab", tab);
			List<Collectibles.Entry> all = Collectibles.ALL.stream().filter(e -> e.tab().equals(tab)).toList();
			o.addProperty("total", all.size());
			o.addProperty("owned", all.stream().filter(e -> c.owns(e.id())).count());
			tabs.add(o);
		}
		root.add("collection", tabs);
		ModNetworking.openScreen(p, "codex", root.toString());
	}

	/** arg: "<몹>" — 그 몹의 다음 처치 보상 단계를 받음. */
	public static void claim(ServerPlayer p, String mob) {
		CodexData d = get(p);
		int kills = d.kills().getOrDefault(mob, 0);
		for (int t = 0; t < TIERS.length; t++) {
			String key = mob + ":" + TIERS[t];
			if (d.claimed().contains(key)) {
				continue;
			}
			if (kills >= TIERS[t] && MOBS.contains(mob)) {
				List<String> claimed = new ArrayList<>(d.claimed());
				claimed.add(key);
				p.setAttached(ModAttachments.CODEX, new CodexData(d.kills(), d.firstKill(), List.copyOf(claimed)));
				RpgState.addCoins(p, TIER_COINS[t]);
				p.sendSystemMessage(Component.translatable("message.wildrpg.codex.claimed",
						Component.translatable("entity.minecraft." + mob), TIERS[t], TIER_COINS[t]).withStyle(ChatFormatting.GOLD));
			}
			break;
		}
		open(p);
	}
}
