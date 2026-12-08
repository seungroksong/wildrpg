package com.wildrpg.network;

import com.wildrpg.forge.AppraiserService;
import com.wildrpg.forge.ForgeService;
import com.wildrpg.skill.SkillService;
import com.wildrpg.quest.QuestService;
import com.wildrpg.shop.ShopService;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.server.level.ServerPlayer;

public final class ModNetworking {
	private ModNetworking() {
	}

	public static void init() {
		PayloadTypeRegistry.clientboundPlay().register(Payloads.OpenScreen.TYPE, Payloads.OpenScreen.CODEC);
		PayloadTypeRegistry.clientboundPlay().register(Payloads.ForgeResult.TYPE, Payloads.ForgeResult.CODEC);

		PayloadTypeRegistry.serverboundPlay().register(Payloads.RequestScreen.TYPE, Payloads.RequestScreen.CODEC);
		PayloadTypeRegistry.serverboundPlay().register(Payloads.ShopBuy.TYPE, Payloads.ShopBuy.CODEC);
		PayloadTypeRegistry.serverboundPlay().register(Payloads.ShopSell.TYPE, Payloads.ShopSell.CODEC);
		PayloadTypeRegistry.serverboundPlay().register(Payloads.QuestAction.TYPE, Payloads.QuestAction.CODEC);
		PayloadTypeRegistry.serverboundPlay().register(Payloads.ForgeAction.TYPE, Payloads.ForgeAction.CODEC);

		PayloadTypeRegistry.serverboundPlay().register(Payloads.RpgAction.TYPE, Payloads.RpgAction.CODEC);

		ServerPlayNetworking.registerGlobalReceiver(Payloads.RequestScreen.TYPE, (payload, context) -> {
			if ("quests".equals(payload.screen())) {
				QuestService.open(context.player());
			} else if ("skills".equals(payload.screen())) {
				SkillService.open(context.player());
			} else if ("codex".equals(payload.screen())) {
				com.wildrpg.collection.CodexService.open(context.player());
			} else if ("wardrobe".equals(payload.screen())) {
				com.wildrpg.collection.CollectionService.open(context.player());
			}
		});
		ServerPlayNetworking.registerGlobalReceiver(Payloads.RpgAction.TYPE, (payload, context) -> {
			switch (payload.action()) {
				case "learn_skill" -> SkillService.learn(context.player(), payload.arg());
				case "appraise" -> AppraiserService.appraise(context.player());
				case "codex_claim" -> com.wildrpg.collection.CodexService.claim(context.player(), payload.arg());
				case "bank_deposit" -> com.wildrpg.economy.BankService.deposit(context.player(), payload.arg());
				case "bank_withdraw" -> com.wildrpg.economy.BankService.withdraw(context.player(), payload.arg());
				case "cos_buy" -> com.wildrpg.collection.CollectionService.buy(context.player(), payload.arg());
				case "cos_equip" -> com.wildrpg.collection.CollectionService.equip(context.player(), payload.arg());
				case "cos_unequip" -> com.wildrpg.collection.CollectionService.unequip(context.player(), payload.arg());
				case "mount_skill" -> com.wildrpg.collection.MountService.skill(context.player());
				default -> {
				}
			}
		});
		ServerPlayNetworking.registerGlobalReceiver(Payloads.ShopBuy.TYPE, (payload, context) ->
				ShopService.buy(context.player(), payload.entryId(), payload.quantity()));
		ServerPlayNetworking.registerGlobalReceiver(Payloads.ShopSell.TYPE, (payload, context) ->
				ShopService.sell(context.player(), payload.itemId(), payload.all()));
		ServerPlayNetworking.registerGlobalReceiver(Payloads.QuestAction.TYPE, (payload, context) -> {
			ServerPlayer player = context.player();
			if ("claim".equals(payload.action())) {
				QuestService.claim(player, payload.slot());
			} else if ("reroll".equals(payload.action())) {
				QuestService.reroll(player, payload.slot());
			}
		});
		ServerPlayNetworking.registerGlobalReceiver(Payloads.ForgeAction.TYPE, (payload, context) ->
				ForgeService.forge(context.player(), payload.useStone(), payload.useLegendaryStone(), payload.useProtection()));
	}

	public static void openScreen(ServerPlayer player, String screen, String json) {
		ServerPlayNetworking.send(player, new Payloads.OpenScreen(screen, json));
	}
}
