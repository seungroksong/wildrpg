package com.wildrpg.registry;

import com.wildrpg.WildRpgMod;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;

/**
 * 1단계 아이템. 텍스처·모델 JSON은 assets/wildrpg/ 에 이미 있습니다.
 * 사용(우클릭) 동작은 event/ItemUseHandler 에서 처리합니다.
 */
public final class ModItems {
	public static final List<Item> ALL = new ArrayList<>();

	public static final Item GOLD_COIN = register("gold_coin", Rarity.COMMON, 64);
	public static final Item ENHANCEMENT_STONE = register("enhancement_stone", Rarity.UNCOMMON, 64);
	public static final Item LEGENDARY_ENHANCEMENT_STONE = register("legendary_enhancement_stone", Rarity.EPIC, 64);
	public static final Item PROTECTION_SCROLL = register("protection_scroll", Rarity.RARE, 16);
	public static final Item RETURN_SCROLL = register("return_scroll", Rarity.COMMON, 16);
	public static final Item SOUL_PROTECTION_VOW = register("soul_protection_vow", Rarity.RARE, 16);
	public static final Item ANCIENT_RELIC_CHEST = register("ancient_relic_chest", Rarity.RARE, 16);

	// 3단계(보스)·4단계(탈것)에서 동작이 붙는 아이템. 지금은 등록만 해 둡니다.
	public static final Item MOSS_SUMMON_STONE = register("moss_summon_stone", Rarity.UNCOMMON, 16);
	public static final Item FROST_SUMMON_STONE = register("frost_summon_stone", Rarity.RARE, 16);
	public static final Item LAVA_SUMMON_STONE = register("lava_summon_stone", Rarity.RARE, 16);
	public static final Item VOID_SUMMON_STONE = register("void_summon_stone", Rarity.EPIC, 16);
	public static final Item MOUNT_TOKEN_DIRE_WOLF = register("mount_token_dire_wolf", Rarity.RARE, 1);
	public static final Item MOUNT_TOKEN_CLOUD_SHEEP = register("mount_token_cloud_sheep", Rarity.RARE, 1);
	public static final Item SPORE_HEART = register("spore_heart", Rarity.RARE, 64);
	public static final Item SCULK_ECLIPSE_CROWN = register("sculk_eclipse_crown", Rarity.EPIC, 1);
	public static final Item VOID_RIFT_SCYTHE = register("void_rift_scythe", Rarity.EPIC, 1);

	public static final ResourceKey<CreativeModeTab> TAB_KEY = ResourceKey.create(Registries.CREATIVE_MODE_TAB, WildRpgMod.id("main"));

	private ModItems() {
	}

	private static Item register(String path, Rarity rarity, int maxStack) {
		Identifier id = WildRpgMod.id(path);
		ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id);
		Item item = new Item(new Item.Properties().setId(key).rarity(rarity).stacksTo(maxStack));
		Registry.register(BuiltInRegistries.ITEM, id, item);
		ALL.add(item);
		return item;
	}

	public static void init() {
		Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, TAB_KEY, FabricCreativeModeTab.builder()
				.title(Component.translatable("itemGroup.wildrpg"))
				.icon(() -> new ItemStack(GOLD_COIN))
				.displayItems((params, output) -> {
					output.accept(ModBlocks.MARKET_STALL);
					output.accept(ModBlocks.QUEST_BOARD);
					output.accept(ModBlocks.FORGE_ANVIL);
					output.accept(ModBlocks.APPRAISER_DESK);
					output.accept(ModBlocks.BANK_VAULT);
					output.accept(ModBlocks.WARDROBE_MIRROR);
					output.accept(ModBlocks.DUNGEON_GATE);
					for (Item item : ALL) {
						output.accept(item);
					}
				})
				.build());
	}
}
