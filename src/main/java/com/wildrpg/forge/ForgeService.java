package com.wildrpg.forge;

import com.google.gson.JsonObject;
import com.wildrpg.WildRpgMod;
import com.wildrpg.data.GameData;
import com.wildrpg.data.GameData.ForgeConfig;
import com.wildrpg.data.GameData.ForgeLevel;
import com.wildrpg.economy.RpgState;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.network.Payloads;
import com.wildrpg.registry.ModComponents;
import com.wildrpg.registry.ModItems;
import com.wildrpg.registry.ModSounds;
import com.wildrpg.util.InventoryUtil;
import java.util.Optional;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemAttributeModifiers;

/**
 * 대장장이 강화 (기획서 5-3, 5-5). 주 손에 든 무기를 +1 ~ +10 까지 강화합니다.
 * 강화 단계는 아이템의 wildrpg:enhance_level 컴포넌트에, 추가 공격력은 공격력 속성 수정치로 저장됩니다.
 */
public final class ForgeService {
	public static final Identifier BONUS_ID = WildRpgMod.id("forge_bonus");

	public static final int SUCCESS = 0;
	public static final int KEEP = 1;
	public static final int DROP = 2;
	public static final int PROTECTED = 3;

	private ForgeService() {
	}

	public static int levelOf(ItemStack stack) {
		Integer level = stack.get(ModComponents.ENHANCE_LEVEL);
		return level == null ? 0 : level;
	}

	/** 공격력 속성이 있는 아이템(검, 도끼, 삼지창, 철퇴 등)만 강화할 수 있습니다. */
	public static boolean canForge(ItemStack stack) {
		if (stack.isEmpty()) {
			return false;
		}
		ItemAttributeModifiers mods = stack.getOrDefault(DataComponents.ATTRIBUTE_MODIFIERS, ItemAttributeModifiers.EMPTY);
		return mods.modifiers().stream().anyMatch(e -> e.attribute().equals(Attributes.ATTACK_DAMAGE));
	}

	public static void open(ServerPlayer player) {
		ForgeConfig cfg = GameData.forge;
		ItemStack held = player.getMainHandItem();
		JsonObject root = new JsonObject();
		root.addProperty("can_forge", canForge(held));
		int level = levelOf(held);
		root.addProperty("level", level);
		root.addProperty("max", cfg.maxLevel());
		root.addProperty("attack_now", cfg.attackBonusAt(level));
		Optional<ForgeLevel> next = cfg.level(level + 1);
		root.addProperty("has_next", next.isPresent() && level < cfg.maxLevel());
		next.ifPresent(n -> {
			root.addProperty("cost", n.costCoins());
			root.addProperty("success", n.successPercent());
			root.addProperty("drop", n.dropPercent());
			root.addProperty("attack_next", n.attackBonus());
		});
		root.addProperty("stone_bonus", cfg.stoneBonusPercent());
		root.addProperty("legendary_bonus", cfg.legendaryStoneBonusPercent());
		root.addProperty("stones", InventoryUtil.count(player, ModItems.ENHANCEMENT_STONE));
		root.addProperty("legendary_stones", InventoryUtil.count(player, ModItems.LEGENDARY_ENHANCEMENT_STONE));
		root.addProperty("protections", InventoryUtil.count(player, ModItems.PROTECTION_SCROLL));
		ModNetworking.openScreen(player, "forge", root.toString());
	}

	public static void forge(ServerPlayer player, boolean useStone, boolean useLegendary, boolean useProtection) {
		ForgeConfig cfg = GameData.forge;
		ItemStack held = player.getMainHandItem();
		if (!canForge(held)) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.forge_need_weapon").withStyle(ChatFormatting.RED));
			open(player);
			return;
		}
		int level = levelOf(held);
		Optional<ForgeLevel> found = cfg.level(level + 1);
		if (level >= cfg.maxLevel() || found.isEmpty()) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.forge_max").withStyle(ChatFormatting.GOLD));
			open(player);
			return;
		}
		ForgeLevel step = found.get();

		// 보조 재료가 실제로 있는지 먼저 확인
		boolean legendary = useLegendary && InventoryUtil.count(player, ModItems.LEGENDARY_ENHANCEMENT_STONE) > 0;
		boolean stone = !legendary && useStone && InventoryUtil.count(player, ModItems.ENHANCEMENT_STONE) > 0;
		boolean protect = useProtection && InventoryUtil.count(player, ModItems.PROTECTION_SCROLL) > 0;

		if (!RpgState.trySpend(player, step.costCoins())) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.not_enough_coins", step.costCoins()).withStyle(ChatFormatting.RED));
			open(player);
			return;
		}
		if (legendary) {
			InventoryUtil.remove(player, ModItems.LEGENDARY_ENHANCEMENT_STONE, 1);
		} else if (stone) {
			InventoryUtil.remove(player, ModItems.ENHANCEMENT_STONE, 1);
		}

		int success = step.successPercent()
				+ (legendary ? cfg.legendaryStoneBonusPercent() : 0)
				+ (stone ? cfg.stoneBonusPercent() : 0);
		int roll = player.getRandom().nextInt(100);
		int outcome;
		int newLevel = level;
		if (roll < success) {
			outcome = SUCCESS;
			newLevel = level + 1;
		} else if (player.getRandom().nextInt(100) < step.dropPercent()) {
			if (protect) {
				// 보호 주문서는 실제로 하락을 막았을 때만 소모합니다.
				InventoryUtil.remove(player, ModItems.PROTECTION_SCROLL, 1);
				outcome = PROTECTED;
			} else {
				outcome = DROP;
				newLevel = Math.max(0, level - 1);
			}
		} else {
			outcome = KEEP;
		}

		if (newLevel != level) {
			applyLevel(held, newLevel);
		}

		// 망치 3타 소리는 클라이언트 화면이 직접 냅니다 (ForgeScreen).
		if (outcome == SUCCESS) {
			RpgState.playSound(player, ModSounds.FORGE_SUCCESS, 1.0F, 1.0F);
			player.sendSystemMessage(Component.translatable("message.wildrpg.forge_success", newLevel).withStyle(ChatFormatting.GOLD));
		} else {
			RpgState.playSound(player, ModSounds.FORGE_FAIL, 1.0F, 1.0F);
			String key = switch (outcome) {
				case DROP -> "message.wildrpg.forge_drop";
				case PROTECTED -> "message.wildrpg.forge_protected";
				default -> "message.wildrpg.forge_keep";
			};
			player.sendSystemMessage(Component.translatable(key, newLevel).withStyle(ChatFormatting.GRAY));
		}
		ServerPlayNetworking.send(player, new Payloads.ForgeResult(outcome, newLevel));
		open(player);
	}

	public static void applyLevel(ItemStack stack, int level) {
		stack.set(ModComponents.ENHANCE_LEVEL, level);
		double bonus = GameData.forge.attackBonusAt(level);
		ItemAttributeModifiers base = stack.getOrDefault(DataComponents.ATTRIBUTE_MODIFIERS, ItemAttributeModifiers.EMPTY);
		AttributeModifier modifier = new AttributeModifier(BONUS_ID, bonus, AttributeModifier.Operation.ADD_VALUE);
		// 같은 ID 수정치는 덮어쓰므로 단계가 내려가도 값만 바뀝니다.
		stack.set(DataComponents.ATTRIBUTE_MODIFIERS, base.withModifierAdded(Attributes.ATTACK_DAMAGE, modifier, EquipmentSlotGroup.MAINHAND));
	}
}
