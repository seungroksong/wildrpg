package com.wildrpg.data;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/**
 * 플레이어 영속 데이터 (기획서 13-4). Fabric Data Attachment 로 저장되고, 본인 클라이언트에만 동기화됩니다.
 * 값을 바꿀 때는 새 레코드를 만들어 setAttached 해야 저장·동기화가 됩니다 (RpgState 사용).
 */
public record PlayerRpgData(
		long coins,
		int adventureLevel,
		int adventureXp,
		List<String> unlockedBosses,
		List<QuestProgress> dailyQuests,
		long lastDailyResetDay,
		long deathLostCoins,
		boolean allClearClaimed
) {
	public static final int MAX_LEVEL = 30;

	public static final PlayerRpgData EMPTY = new PlayerRpgData(0, 1, 0, List.of(), List.of(), -1, 0, false);

	public static final Codec<PlayerRpgData> CODEC = RecordCodecBuilder.create(i -> i.group(
			Codec.LONG.optionalFieldOf("coins", 0L).forGetter(PlayerRpgData::coins),
			Codec.INT.optionalFieldOf("adventure_level", 1).forGetter(PlayerRpgData::adventureLevel),
			Codec.INT.optionalFieldOf("adventure_xp", 0).forGetter(PlayerRpgData::adventureXp),
			Codec.STRING.listOf().optionalFieldOf("unlocked_bosses", List.of()).forGetter(PlayerRpgData::unlockedBosses),
			QuestProgress.CODEC.listOf().optionalFieldOf("daily_quests", List.of()).forGetter(PlayerRpgData::dailyQuests),
			Codec.LONG.optionalFieldOf("last_daily_reset_day", -1L).forGetter(PlayerRpgData::lastDailyResetDay),
			Codec.LONG.optionalFieldOf("death_lost_coins", 0L).forGetter(PlayerRpgData::deathLostCoins),
			Codec.BOOL.optionalFieldOf("all_clear_claimed", false).forGetter(PlayerRpgData::allClearClaimed)
	).apply(i, PlayerRpgData::new));

	public static final StreamCodec<RegistryFriendlyByteBuf, PlayerRpgData> STREAM_CODEC = ByteBufCodecs.fromCodecWithRegistries(CODEC);

	/** 레벨 L에서 L+1로 가는 데 필요한 모험 경험치. */
	public static int xpToNext(int level) {
		return 100 + (level - 1) * 60;
	}

	public PlayerRpgData withCoins(long value) {
		return new PlayerRpgData(Math.max(0, value), adventureLevel, adventureXp, unlockedBosses, dailyQuests, lastDailyResetDay, deathLostCoins, allClearClaimed);
	}

	public PlayerRpgData withLevelXp(int level, int xp) {
		return new PlayerRpgData(coins, level, xp, unlockedBosses, dailyQuests, lastDailyResetDay, deathLostCoins, allClearClaimed);
	}

	public PlayerRpgData withBossUnlocked(String bossId) {
		if (unlockedBosses.contains(bossId)) {
			return this;
		}
		List<String> list = new ArrayList<>(unlockedBosses);
		list.add(bossId);
		return new PlayerRpgData(coins, adventureLevel, adventureXp, List.copyOf(list), dailyQuests, lastDailyResetDay, deathLostCoins, allClearClaimed);
	}

	public PlayerRpgData withQuests(List<QuestProgress> quests, long resetDay, boolean allClear) {
		return new PlayerRpgData(coins, adventureLevel, adventureXp, unlockedBosses, List.copyOf(quests), resetDay, deathLostCoins, allClear);
	}

	public PlayerRpgData withQuest(int slot, QuestProgress quest) {
		List<QuestProgress> list = new ArrayList<>(dailyQuests);
		list.set(slot, quest);
		return new PlayerRpgData(coins, adventureLevel, adventureXp, unlockedBosses, List.copyOf(list), lastDailyResetDay, deathLostCoins, allClearClaimed);
	}

	public PlayerRpgData withDeathLostCoins(long value) {
		return new PlayerRpgData(coins, adventureLevel, adventureXp, unlockedBosses, dailyQuests, lastDailyResetDay, Math.max(0, value), allClearClaimed);
	}

	public PlayerRpgData withAllClearClaimed(boolean value) {
		return new PlayerRpgData(coins, adventureLevel, adventureXp, unlockedBosses, dailyQuests, lastDailyResetDay, deathLostCoins, value);
	}
}
