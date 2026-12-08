package com.wildrpg.economy;

import com.google.gson.JsonObject;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModAttachments.BankAccount;
import com.wildrpg.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

/**
 * 은행 (기획서 7-2·10절). 맡긴 코인은 사망 시 10% 손실에서 빠지고, 게임 안 하루마다 1% 이자.
 * 이자는 예금 100,000 까지만 붙음. 은행 금고 블록 우클릭 또는 /rpg bank 로 엶.
 */
public final class BankService {
	public static final double DAILY_RATE = 0.01;
	public static final long INTEREST_CAP = 100_000;
	/** 오래 비운 서버에서 한꺼번에 붙는 날 수 상한. */
	private static final long MAX_CATCH_UP_DAYS = 30;

	private BankService() {
	}

	static long gameDay(MinecraftServer server) {
		return server.overworld().getOverworldClockTime() / 24000L;
	}

	static long interest(long balance) {
		return (long) Math.floor(Math.min(balance, INTEREST_CAP) * DAILY_RATE);
	}

	/** 밀린 이자를 붙이고 계좌를 돌려줌. */
	public static BankAccount settle(ServerPlayer player) {
		BankAccount account = player.getAttachedOrCreate(ModAttachments.BANK);
		long today = gameDay(player.level().getServer());
		if (account.lastDay() == today) {
			return account;
		}
		long balance = account.balance();
		long earned = 0;
		// 시간을 되돌린 경우(/time set)는 날짜만 맞춤
		if (account.lastDay() >= 0 && today > account.lastDay()) {
			long days = Math.min(today - account.lastDay(), MAX_CATCH_UP_DAYS);
			for (int d = 0; d < days; d++) {
				long add = interest(balance);
				balance += add;
				earned += add;
			}
		}
		account = new BankAccount(balance, today);
		player.setAttached(ModAttachments.BANK, account);
		if (earned > 0) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.bank.interest", earned, balance).withStyle(ChatFormatting.GOLD));
		}
		return account;
	}

	public static void tick(MinecraftServer server) {
		for (ServerPlayer player : server.getPlayerList().getPlayers()) {
			settle(player);
		}
	}

	public static void open(ServerPlayer player) {
		BankAccount account = settle(player);
		JsonObject root = new JsonObject();
		root.addProperty("balance", account.balance());
		root.addProperty("next", interest(account.balance()));
		root.addProperty("cap", INTEREST_CAP);
		ModNetworking.openScreen(player, "bank", root.toString());
	}

	/** arg: 금액 또는 "all". */
	public static void deposit(ServerPlayer player, String arg) {
		BankAccount account = settle(player);
		long amount = parse(arg, RpgState.coins(player));
		if (amount > 0 && RpgState.trySpend(player, amount)) {
			player.setAttached(ModAttachments.BANK, new BankAccount(account.balance() + amount, account.lastDay()));
		}
		open(player);
	}

	public static void withdraw(ServerPlayer player, String arg) {
		BankAccount account = settle(player);
		long amount = parse(arg, account.balance());
		if (amount > 0 && amount <= account.balance()) {
			player.setAttached(ModAttachments.BANK, new BankAccount(account.balance() - amount, account.lastDay()));
			RpgState.addCoins(player, amount);
		} else {
			RpgState.playSound(player, ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
		}
		open(player);
	}

	private static long parse(String arg, long all) {
		if ("all".equals(arg)) {
			return all;
		}
		try {
			return Long.parseLong(arg);
		} catch (NumberFormatException e) {
			return 0;
		}
	}

	/** 자체 점검: java -ea 로 실행. */
	public static void main(String[] args) {
		assert interest(0) == 0;
		assert interest(99) == 0;
		assert interest(1000) == 10;
		assert interest(100_000) == 1000;
		assert interest(5_000_000) == 1000;
		assert parse("all", 42) == 42 && parse("100", 0) == 100 && parse("x", 5) == 0;
		System.out.println("BankService ok");
	}
}
