package com.wildrpg.forge;

import com.google.gson.JsonObject;
import com.wildrpg.WildRpgMod;
import com.wildrpg.economy.RpgState;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.registry.ModComponents;
import com.wildrpg.registry.ModSounds;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.equipment.Equippable;

/**
 * 감정사 (기획서 7-2): 100코인으로 장비의 감정 능력치 1줄을 새로 뽑습니다.
 * 무기는 공격력·공격 속도·최대 체력, 방어구는 방어·최대 체력·이동 속도 중 하나.
 * 등급은 뽑힌 값이 범위의 어디쯤인지로 정합니다 (일반 50% / 희귀 30% / 영웅 15% / 전설 5%).
 */
public final class AppraiserService {
	public static final int COST = 100;
	public static final Identifier APPRAISAL_ID = WildRpgMod.id("appraisal");

	private record Roll(String key, Holder<Attribute> attribute, double min, double max, AttributeModifier.Operation op) {
	}

	private static final List<Roll> WEAPON = List.of(
			new Roll("attack_damage", Attributes.ATTACK_DAMAGE, 0.5, 3.0, AttributeModifier.Operation.ADD_VALUE),
			new Roll("attack_speed", Attributes.ATTACK_SPEED, 0.05, 0.3, AttributeModifier.Operation.ADD_VALUE),
			new Roll("max_health", Attributes.MAX_HEALTH, 1.0, 4.0, AttributeModifier.Operation.ADD_VALUE));
	private static final List<Roll> ARMOR = List.of(
			new Roll("armor", Attributes.ARMOR, 0.5, 2.0, AttributeModifier.Operation.ADD_VALUE),
			new Roll("max_health", Attributes.MAX_HEALTH, 1.0, 4.0, AttributeModifier.Operation.ADD_VALUE),
			new Roll("movement_speed", Attributes.MOVEMENT_SPEED, 0.02, 0.06, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));

	private AppraiserService() {
	}

	/** 감정 가능한 슬롯. 무기(공격력 속성 있음)는 주 손, 방어구는 착용 부위. 아니면 null. */
	static EquipmentSlotGroup slotOf(ItemStack stack) {
		if (stack.isEmpty()) {
			return null;
		}
		Equippable eq = stack.get(DataComponents.EQUIPPABLE);
		if (eq != null && eq.slot().isArmor()) {
			return EquipmentSlotGroup.bySlot(eq.slot());
		}
		return ForgeService.canForge(stack) ? EquipmentSlotGroup.MAINHAND : null;
	}

	public static void open(ServerPlayer player) {
		ItemStack held = player.getMainHandItem();
		JsonObject root = new JsonObject();
		root.addProperty("can", slotOf(held) != null);
		root.addProperty("item", net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(held.getItem()).toString());
		root.addProperty("current", held.getOrDefault(ModComponents.APPRAISAL, ""));
		root.addProperty("cost", COST);
		ModNetworking.openScreen(player, "appraiser", root.toString());
	}

	public static void appraise(ServerPlayer player) {
		ItemStack held = player.getMainHandItem();
		EquipmentSlotGroup slot = slotOf(held);
		if (slot == null) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.appraise_need_gear").withStyle(ChatFormatting.RED));
			open(player);
			return;
		}
		if (!RpgState.trySpend(player, COST)) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.not_enough_coins", COST).withStyle(ChatFormatting.RED));
			open(player);
			return;
		}
		RandomSource random = player.getRandom();
		List<Roll> pool = slot == EquipmentSlotGroup.MAINHAND ? WEAPON : ARMOR;
		Roll roll = pool.get(random.nextInt(pool.size()));
		float t = random.nextFloat();
		// 높은 값일수록 드물게: t^2 로 값 위치를 정하고, 등급은 그 위치로.
		double pos = t * t;
		double value = roll.min() + (roll.max() - roll.min()) * pos;
		value = Math.round(value * 100) / 100.0;
		String grade = pos >= 0.95 ? "legendary" : pos >= 0.80 ? "epic" : pos >= 0.50 ? "rare" : "common";

		apply(held, roll.attribute(), new AttributeModifier(APPRAISAL_ID, value, roll.op()), slot);
		held.set(ModComponents.APPRAISAL, roll.key() + "|" + value + "|" + grade);
		RpgState.playSound(player, grade.equals("legendary") || grade.equals("epic") ? ModSounds.FORGE_SUCCESS : ModSounds.COIN_SPEND, 0.8F, 1.2F);
		player.sendSystemMessage(Component.translatable("message.wildrpg.appraised",
				Component.translatable("appraisal.wildrpg." + roll.key()), value,
				Component.translatable("rarity.wildrpg." + grade)).withStyle(ChatFormatting.AQUA));
		open(player);
	}

	/** 이전 감정 줄(같은 id)을 속성과 상관없이 지우고 새 줄을 붙입니다. */
	private static void apply(ItemStack stack, Holder<Attribute> attribute, AttributeModifier modifier, EquipmentSlotGroup slot) {
		ItemAttributeModifiers base = stack.getOrDefault(DataComponents.ATTRIBUTE_MODIFIERS, ItemAttributeModifiers.EMPTY);
		List<ItemAttributeModifiers.Entry> kept = new ArrayList<>();
		for (ItemAttributeModifiers.Entry e : base.modifiers()) {
			if (!e.modifier().id().equals(APPRAISAL_ID)) {
				kept.add(e);
			}
		}
		kept.add(new ItemAttributeModifiers.Entry(attribute, modifier, slot));
		stack.set(DataComponents.ATTRIBUTE_MODIFIERS, new ItemAttributeModifiers(List.copyOf(kept)));
	}
}
