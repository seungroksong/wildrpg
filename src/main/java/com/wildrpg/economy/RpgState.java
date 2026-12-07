package com.wildrpg.economy;

import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;

/** 플레이어 RPG 데이터 읽기·쓰기와 코인/경험치 처리를 한 곳에 모읍니다. */
public final class RpgState {
	private RpgState() {
	}

	public static PlayerRpgData get(ServerPlayer player) {
		return player.getAttachedOrCreate(ModAttachments.RPG);
	}

	public static void set(ServerPlayer player, PlayerRpgData data) {
		player.setAttached(ModAttachments.RPG, data);
	}

	public static long coins(ServerPlayer player) {
		return get(player).coins();
	}

	public static void addCoins(ServerPlayer player, long amount) {
		if (amount <= 0) {
			return;
		}
		PlayerRpgData data = get(player);
		set(player, data.withCoins(data.coins() + amount));
		playSound(player, ModSounds.COIN_GAIN, 0.6F, 0.92F + player.getRandom().nextFloat() * 0.16F);
	}

	/** 잔액이 충분하면 차감하고 true. 부족하면 아무것도 하지 않고 false. */
	public static boolean trySpend(ServerPlayer player, long amount) {
		PlayerRpgData data = get(player);
		if (amount < 0 || data.coins() < amount) {
			playSound(player, ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
			return false;
		}
		set(player, data.withCoins(data.coins() - amount));
		if (amount > 0) {
			playSound(player, ModSounds.COIN_SPEND, 0.7F, 1.0F);
		}
		return true;
	}

	public static void addXp(ServerPlayer player, int amount) {
		if (amount <= 0) {
			return;
		}
		PlayerRpgData data = get(player);
		int level = data.adventureLevel();
		int xp = data.adventureXp() + amount;
		boolean leveled = false;
		while (level < PlayerRpgData.MAX_LEVEL && xp >= PlayerRpgData.xpToNext(level)) {
			xp -= PlayerRpgData.xpToNext(level);
			level++;
			leveled = true;
		}
		if (level >= PlayerRpgData.MAX_LEVEL) {
			xp = 0;
		}
		set(player, data.withLevelXp(level, xp));
		if (leveled) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.level_up", level).withStyle(ChatFormatting.GOLD));
			playSound(player, ModSounds.QUEST_COMPLETE, 0.8F, 1.4F);
		}
	}

	public static boolean isBossDefeated(ServerPlayer player, String bossId) {
		return get(player).unlockedBosses().contains(bossId);
	}

	public static void playSound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
		player.level().playSound(null, player.getX(), player.getY(), player.getZ(), sound, SoundSource.PLAYERS, volume, pitch);
	}

	/**
	 * 매일 갱신 기준 날짜 번호. reset_hour_utc=15 는 한국 시간 자정입니다.
	 */
	public static long dayIndex(int resetHourUtc) {
		long shifted = System.currentTimeMillis() - resetHourUtc * 3_600_000L;
		return Math.floorDiv(shifted, 86_400_000L);
	}
}
