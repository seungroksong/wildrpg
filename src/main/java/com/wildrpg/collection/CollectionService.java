package com.wildrpg.collection;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.wildrpg.WildRpgMod;
import com.wildrpg.boss.BossDefs;
import com.wildrpg.collection.Collectibles.Entry;
import com.wildrpg.data.CollectionData;
import com.wildrpg.economy.RpgState;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModSounds;
import java.time.LocalDate;
import java.time.Month;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.chat.Style;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.scores.PlayerTeam;
import net.minecraft.world.scores.Scoreboard;

/** 꾸미기 옷장 + 꾸미기 상점 + 마구간 (기획서 11·12절). J 키 또는 /rpg wardrobe. */
public final class CollectionService {
	private static final int WEEKLY_DISCOUNT = 20;

	private CollectionService() {
	}

	public static CollectionData get(ServerPlayer p) {
		return p.getAttachedOrCreate(ModAttachments.COLLECTION);
	}

	private static void set(ServerPlayer p, CollectionData d) {
		p.setAttached(ModAttachments.COLLECTION, d);
	}

	// ---------- 이번 주 상품 ----------

	static long week() {
		return Math.floorDiv(RpgState.dayIndex(15), 7);
	}

	/** 이번 주 할인 3종: 주간 한정 1종(돌아가며) + 일반 꾸미기 2종(무작위). */
	public static List<String> featured() {
		List<Entry> limited = Collectibles.ALL.stream().filter(e -> e.source().equals("limited")).toList();
		List<Entry> normal = new ArrayList<>(Collectibles.ALL.stream()
				.filter(e -> e.source().equals("shop") && !e.tab().equals("mount") && !e.tab().equals("pet")).toList());
		long w = week();
		List<String> out = new ArrayList<>();
		out.add(limited.get((int) Math.floorMod(w, limited.size())).id());
		java.util.Collections.shuffle(normal, new Random(w * 31 + 7));
		out.add(normal.get(0).id());
		out.add(normal.get(1).id());
		return out;
	}

	static boolean winter() {
		Month m = LocalDate.now().getMonth();
		return m == Month.DECEMBER || m == Month.JANUARY || m == Month.FEBRUARY;
	}

	static int priceOf(Entry e, List<String> featured) {
		return featured.contains(e.id()) ? e.price() * (100 - WEEKLY_DISCOUNT) / 100 : e.price();
	}

	/** 살 수 없으면 이유 lang 키, 살 수 있으면 null. */
	static String lockKey(Entry e, List<String> featured) {
		if (e.price() <= 0) {
			return e.fromBoss() ? "gui.wildrpg.wardrobe.from_boss" : "gui.wildrpg.wardrobe.from_" + e.source();
		}
		if (e.source().equals("limited") && !featured.contains(e.id())) {
			return "gui.wildrpg.wardrobe.limited_off";
		}
		if (e.source().equals("season") && !winter()) {
			return "gui.wildrpg.wardrobe.season_off";
		}
		return null;
	}

	// ---------- 화면 ----------

	public static void open(ServerPlayer p) {
		CollectionData d = get(p);
		List<String> featured = featured();
		JsonObject root = new JsonObject();
		JsonArray list = new JsonArray();
		for (Entry e : Collectibles.ALL) {
			JsonObject o = new JsonObject();
			o.addProperty("id", e.id());
			o.addProperty("tab", e.tab());
			o.addProperty("rarity", e.rarity());
			o.addProperty("price", priceOf(e, featured));
			o.addProperty("base_price", e.price());
			o.addProperty("owned", d.owns(e.id()));
			o.addProperty("equipped", e.id().equals(d.equipped(e.tab())) || e.id().equals(MountService.activeId(p)));
			o.addProperty("featured", featured.contains(e.id()));
			String lock = lockKey(e, featured);
			if (lock != null) {
				o.addProperty("lock", lock);
				if (e.fromBoss()) {
					o.addProperty("boss", e.source().substring(5));
				}
			}
			o.addProperty("color", e.color());
			list.add(o);
		}
		root.add("entries", list);
		ModNetworking.openScreen(p, "wardrobe", root.toString());
	}

	// ---------- 동작 ----------

	public static void buy(ServerPlayer p, String id) {
		Entry e = Collectibles.find(id).orElse(null);
		if (e == null || get(p).owns(id)) {
			return;
		}
		List<String> featured = featured();
		if (lockKey(e, featured) != null) {
			RpgState.playSound(p, ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
			return;
		}
		int price = priceOf(e, featured);
		if (!RpgState.trySpend(p, price)) {
			p.sendSystemMessage(Component.translatable("message.wildrpg.not_enough_coins", price).withStyle(ChatFormatting.RED));
			return;
		}
		unlock(p, id);
		open(p);
	}

	/** 새로 얻음 (상점·보스·토큰 아이템). 이미 있으면 false. */
	public static boolean unlock(ServerPlayer p, String id) {
		CollectionData d = get(p);
		if (d.owns(id)) {
			return false;
		}
		set(p, d.withOwned(id));
		RpgState.playSound(p, ModSounds.QUEST_COMPLETE, 0.8F, 1.2F);
		p.sendSystemMessage(Component.translatable("message.wildrpg.collect.unlocked",
				Component.translatable("collect.wildrpg." + id)).withStyle(ChatFormatting.LIGHT_PURPLE));
		return true;
	}

	/** 착용 / 펫 부르기 / 탈것 타기. */
	public static void equip(ServerPlayer p, String id) {
		Entry e = Collectibles.find(id).orElse(null);
		if (e == null || !get(p).owns(id)) {
			return;
		}
		if (e.tab().equals("mount")) {
			MountService.summon(p, e);
			return;
		}
		set(p, get(p).withEquipped(e.tab(), id));
		if (e.tab().equals("pet")) {
			PetService.summon(p);
		}
		if (e.tab().equals("title")) {
			refreshTitle(p);
		}
		open(p);
	}

	public static void unequip(ServerPlayer p, String tab) {
		set(p, get(p).withEquipped(tab, null));
		if (tab.equals("pet")) {
			PetService.dismiss(p);
		}
		if (tab.equals("mount")) {
			MountService.dismiss(p);
		}
		if (tab.equals("title")) {
			refreshTitle(p);
		}
		open(p);
	}

	/** 보스 첫 처치 → 그 보스의 탈것·펫, 12종 모두 처치 → 고대 사냥꾼의 성좌. */
	public static void onBossCleared(ServerPlayer p, String bossId) {
		for (Entry e : Collectibles.fromBoss(bossId)) {
			unlock(p, e.id());
		}
		boolean all = BossDefs.ALL.stream().map(b -> b.rewardId()).distinct()
				.allMatch(b -> RpgState.isBossDefeated(p, WildRpgMod.id(b).toString()));
		if (all) {
			unlock(p, "hunter_constellation");
			unlock(p, "boss_hunter");
		}
	}

	// ---------- 칭호 색: 이름 앞 [Lv.N] 을 그라데이션으로 (팀 접두어) ----------

	public static void refreshTitle(ServerPlayer p) {
		Scoreboard board = p.level().getServer().getScoreboard();
		String teamName = "wrpg_" + p.getUUID().toString().substring(0, 8);
		String id = get(p).equipped("title");
		Entry e = id == null ? null : Collectibles.find(id).orElse(null);
		PlayerTeam team = board.getPlayerTeam(teamName);
		if (e == null) {
			if (team != null) {
				board.removePlayerTeam(team);
			}
			return;
		}
		if (team == null) {
			team = board.addPlayerTeam(teamName);
		}
		team.setPlayerPrefix(gradient("[Lv." + RpgState.get(p).adventureLevel() + "] ", e.color(), e.color2()));
		board.addPlayerToTeam(p.getScoreboardName(), team);
	}

	static MutableComponent gradient(String text, int from, int to) {
		MutableComponent out = Component.empty();
		int n = Math.max(1, text.length() - 1);
		for (int i = 0; i < text.length(); i++) {
			float t = (float) i / n;
			int r = (int) (((from >> 16) & 255) * (1 - t) + ((to >> 16) & 255) * t);
			int g = (int) (((from >> 8) & 255) * (1 - t) + ((to >> 8) & 255) * t);
			int b = (int) ((from & 255) * (1 - t) + (to & 255) * t);
			out.append(Component.literal(String.valueOf(text.charAt(i))).withStyle(Style.EMPTY.withColor((r << 16) | (g << 8) | b)));
		}
		return out;
	}
}
