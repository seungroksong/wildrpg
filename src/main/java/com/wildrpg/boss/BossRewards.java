package com.wildrpg.boss;

import com.wildrpg.WildRpgMod;
import com.wildrpg.data.GameData;
import com.wildrpg.data.GameData.BossReward;
import com.wildrpg.economy.RpgState;
import com.wildrpg.registry.ModItems;
import com.wildrpg.util.InventoryUtil;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.phys.Vec3;

/** 보스 처치 보상: 근처(48칸)에 있던 참가자 모두에게 코인·경험치·해금·전용 전리품. */
public final class BossRewards {
	private static final double RANGE = 48;

	private BossRewards() {
	}

	public static void grant(ServerLevel level, String bossId, Vec3 at, List<UUID> participants) {
		String entityId = WildRpgMod.id(bossId).toString();
		BossReward reward = GameData.mobCoins.bosses().stream().filter(b -> b.entityId().equals(entityId)).findFirst()
				.orElse(new BossReward(entityId, 100, 0, 100));
		List<ServerPlayer> got = new ArrayList<>();
		for (UUID id : participants) {
			if (level.getEntity(id) instanceof ServerPlayer p && p.position().distanceTo(at) <= RANGE) {
				got.add(p);
			}
		}
		for (ServerPlayer p : level.players()) {
			// 막타 없이 옆에서 같이 싸운 사람도 포함
			if (!got.contains(p) && p.position().distanceTo(at) <= RANGE && !p.isSpectator()) {
				got.add(p);
			}
		}
		for (ServerPlayer p : got) {
			boolean first = !RpgState.isBossDefeated(p, entityId);
			RpgState.set(p, RpgState.get(p).withBossUnlocked(entityId));
			int coins = reward.coins() + (first ? reward.firstClearBonus() : 0);
			RpgState.addCoins(p, coins);
			RpgState.addXp(p, reward.xp());
			com.wildrpg.collection.CodexService.recordKill(p, entityId);
			com.wildrpg.collection.CollectionService.onBossCleared(p, bossId);
			ItemStack loot = loot(bossId);
			Component name = loot.getHoverName();
			InventoryUtil.give(p, loot);
			p.sendSystemMessage(Component.translatable(first ? "message.wildrpg.boss.clear_first" : "message.wildrpg.boss.clear",
					Component.translatable("entity.wildrpg." + bossId), coins, name).withStyle(ChatFormatting.GOLD));
		}
	}

	/** 보스별 전용 전리품 (기획서 9-1·9-2 보상 열). 외형 모델이 나오기 전까지 바닐라 아이템 + 이름 + 능력치. */
	static ItemStack loot(String bossId) {
		return switch (bossId) {
			case "moss_colossus" -> new ItemStack(ModItems.SPORE_HEART);
			case "frost_lich" -> gear(Items.BREEZE_ROD, bossId, Rarity.RARE, EquipmentSlotGroup.MAINHAND,
					Attributes.ATTACK_DAMAGE, 8, Attributes.MOVEMENT_SPEED, 0.01);
			case "basalt_scorpion" -> gear(Items.NETHERITE_CHESTPLATE, bossId, Rarity.EPIC, EquipmentSlotGroup.CHEST,
					Attributes.ARMOR, 10, Attributes.BURNING_TIME, -0.8);
			case "end_rift_knight" -> gear(Items.NETHERITE_SWORD, bossId, Rarity.EPIC, EquipmentSlotGroup.MAINHAND,
					Attributes.ATTACK_DAMAGE, 13, Attributes.ATTACK_SPEED, -2.2);
			case "cauldron_witch" -> gear(Items.CAULDRON, bossId, Rarity.RARE, EquipmentSlotGroup.OFFHAND,
					Attributes.LUCK, 2, Attributes.MAX_HEALTH, 2);
			case "sandstorm_pharaoh" -> gear(Items.GOLDEN_HOE, bossId, Rarity.RARE, EquipmentSlotGroup.MAINHAND,
					Attributes.ATTACK_DAMAGE, 9, Attributes.ATTACK_SPEED, -2.4);
			case "prismarine_kraken" -> gear(Items.TURTLE_HELMET, bossId, Rarity.RARE, EquipmentSlotGroup.HEAD,
					Attributes.ARMOR, 4, Attributes.OXYGEN_BONUS, 3);
			case "lantern_wraith" -> gear(Items.DIAMOND_PICKAXE, bossId, Rarity.RARE, EquipmentSlotGroup.MAINHAND,
					Attributes.BLOCK_BREAK_SPEED, 0.6, Attributes.ATTACK_DAMAGE, 5);
			case "tempest_colossus" -> gear(Items.TRIDENT, bossId, Rarity.EPIC, EquipmentSlotGroup.MAINHAND,
					Attributes.ATTACK_DAMAGE, 11, Attributes.ATTACK_SPEED, -2.8);
			case "deepslate_skeleton_lord" -> gear(Items.NETHERITE_HELMET, bossId, Rarity.EPIC, EquipmentSlotGroup.HEAD,
					Attributes.ARMOR, 5, Attributes.MAX_HEALTH, 4);
			case "blood_moon_hunter" -> gear(Items.LEATHER_CHESTPLATE, bossId, Rarity.RARE, EquipmentSlotGroup.CHEST,
					Attributes.ARMOR, 6, Attributes.MOVEMENT_SPEED, 0.02);
			case "nebula_eclipse_twins" -> gear(Items.AMETHYST_SHARD, bossId, Rarity.EPIC, EquipmentSlotGroup.OFFHAND,
					Attributes.MAX_HEALTH, 6, Attributes.ATTACK_DAMAGE, 2);
			default -> new ItemStack(ModItems.ENHANCEMENT_STONE, 3);
		};
	}

	private static ItemStack gear(Item base, String bossId, Rarity rarity, EquipmentSlotGroup slot,
			Holder<Attribute> a1, double v1, Holder<Attribute> a2, double v2) {
		ItemStack stack = new ItemStack(base);
		stack.set(DataComponents.ITEM_NAME, Component.translatable("item.wildrpg.loot." + bossId));
		stack.set(DataComponents.RARITY, rarity);
		stack.set(DataComponents.MAX_STACK_SIZE, 1);
		// 기본 공격력 대신 보스 무기 수치로 덮어씁니다 (덧셈 값 = 맨손 1 기준 추가 피해)
		stack.set(DataComponents.ATTRIBUTE_MODIFIERS, new ItemAttributeModifiers(List.of(
				new ItemAttributeModifiers.Entry(a1, new AttributeModifier(WildRpgMod.id("loot/" + bossId + "/1"), v1,
						AttributeModifier.Operation.ADD_VALUE), slot),
				new ItemAttributeModifiers.Entry(a2, new AttributeModifier(WildRpgMod.id("loot/" + bossId + "/2"), v2,
						AttributeModifier.Operation.ADD_VALUE), slot))));
		return stack;
	}
}
