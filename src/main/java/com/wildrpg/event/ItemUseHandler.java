package com.wildrpg.event;

import com.wildrpg.boss.BossSpawner;
import com.wildrpg.collection.CollectionService;
import com.wildrpg.economy.RpgState;
import com.wildrpg.skill.SkillService;
import com.wildrpg.registry.ModItems;
import com.wildrpg.util.InventoryUtil;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** 1단계 아이템 우클릭 동작. */
final class ItemUseHandler {
	private ItemUseHandler() {
	}

	static InteractionResult onUse(ServerPlayer player, InteractionHand hand) {
		ItemStack stack = player.getItemInHand(hand);
		Item item = stack.getItem();

		if (item == ModItems.GOLD_COIN) {
			// 모험가 금화: 손에 든 묶음을 전부 코인 잔액으로 넣습니다.
			int n = stack.getCount();
			stack.shrink(n);
			RpgState.addCoins(player, n);
			player.sendSystemMessage(Component.translatable("message.wildrpg.coin_deposit", n).withStyle(ChatFormatting.GOLD));
			return InteractionResult.SUCCESS;
		}
		if (item == ModItems.RETURN_SCROLL) {
			ReturnScroll.start(player, stack);
			return InteractionResult.SUCCESS;
		}
		if (item == ModItems.ANCIENT_RELIC_CHEST) {
			stack.shrink(1);
			openRelicChest(player);
			return InteractionResult.SUCCESS;
		}
		if (item == ModItems.SOUL_PROTECTION_VOW) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.soul_vow_info").withStyle(ChatFormatting.LIGHT_PURPLE));
			return InteractionResult.SUCCESS;
		}
		String[] boss = BossSpawner.stoneBoss(item);
		if (boss != null) {
			if (BossSpawner.useStone(player, boss) && !player.isCreative()) {
				stack.shrink(1);
			}
			return InteractionResult.SUCCESS;
		}
		if (item == ModItems.SPORE_HEART) {
			if (SkillService.useSporeHeart(player)) {
				stack.shrink(1);
			}
			return InteractionResult.SUCCESS;
		}
		String collect = item == ModItems.MOUNT_TOKEN_DIRE_WOLF ? "dire_wolf"
				: item == ModItems.MOUNT_TOKEN_CLOUD_SHEEP ? "cloud_sheep"
				: item == ModItems.SCULK_ECLIPSE_CROWN ? "sculk_eclipse"
				: item == ModItems.VOID_RIFT_SCYTHE ? "void_scythe" : null;
		if (collect != null) {
			// 토큰을 쓰면 옷장(J)에 등록됩니다. 이미 있으면 토큰은 그대로.
			if (CollectionService.unlock(player, collect)) {
				stack.shrink(1);
			} else {
				player.sendSystemMessage(Component.translatable("message.wildrpg.collect.already").withStyle(ChatFormatting.GRAY));
			}
			return InteractionResult.SUCCESS;
		}
		return InteractionResult.PASS;
	}

	/**
	 * 미지의 고대 유물함 (기획서 7-2): 주로 소모품·재료, 낮은 확률로 희귀 보상.
	 * 1단계에는 전설 장비·꾸미기가 없으므로 전설 강화석과 큰 코인 보상으로 대신합니다.
	 */
	private static void openRelicChest(ServerPlayer player) {
		RandomSource random = player.getRandom();
		int roll = random.nextInt(100);
		Component result;
		if (roll < 30) {
			int coins = 40 + random.nextInt(81);
			RpgState.addCoins(player, coins);
			result = Component.translatable("message.wildrpg.relic.coins", coins);
		} else if (roll < 55) {
			InventoryUtil.give(player, ModItems.RETURN_SCROLL, 2);
			result = Component.translatable(ModItems.RETURN_SCROLL.getDescriptionId());
		} else if (roll < 80) {
			InventoryUtil.give(player, ModItems.ENHANCEMENT_STONE, 1);
			result = Component.translatable(ModItems.ENHANCEMENT_STONE.getDescriptionId());
		} else if (roll < 92) {
			InventoryUtil.give(player, ModItems.SOUL_PROTECTION_VOW, 1);
			result = Component.translatable(ModItems.SOUL_PROTECTION_VOW.getDescriptionId());
		} else if (roll < 98) {
			InventoryUtil.give(player, ModItems.PROTECTION_SCROLL, 1);
			result = Component.translatable(ModItems.PROTECTION_SCROLL.getDescriptionId());
		} else {
			InventoryUtil.give(player, ModItems.LEGENDARY_ENHANCEMENT_STONE, 1);
			result = Component.translatable(ModItems.LEGENDARY_ENHANCEMENT_STONE.getDescriptionId());
		}
		player.sendSystemMessage(Component.translatable("message.wildrpg.relic.open", result).withStyle(ChatFormatting.LIGHT_PURPLE));
	}
}
