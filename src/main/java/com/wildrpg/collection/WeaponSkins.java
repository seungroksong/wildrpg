package com.wildrpg.collection;

import java.util.Map;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** 무기 스킨은 같은 종류의 손 무기 외형에만 적용된다. */
public final class WeaponSkins {
	private static final Map<String, Item> EXAMPLES = Map.of(
			"magma_greatsword", Items.IRON_SWORD, "strawberry_sword", Items.IRON_SWORD,
			"void_scythe", Items.IRON_AXE, "frost_longbow", Items.BOW, "vine_bow", Items.BOW,
			"carrot_trident", Items.TRIDENT);

	private WeaponSkins() {
	}

	public static Item example(String skin) {
		return EXAMPLES.get(skin);
	}

	public static boolean matches(String skin, ItemStack stack) {
		return switch (skin) {
			case "magma_greatsword", "strawberry_sword" -> stack.is(ItemTags.SWORDS);
			case "void_scythe" -> stack.is(ItemTags.SWORDS) || stack.is(ItemTags.AXES);
			case "frost_longbow", "vine_bow" -> stack.is(Items.BOW);
			case "carrot_trident" -> stack.is(Items.TRIDENT);
			default -> false;
		};
	}
}
