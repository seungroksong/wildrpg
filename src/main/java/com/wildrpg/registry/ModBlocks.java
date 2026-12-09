package com.wildrpg.registry;

import com.wildrpg.WildRpgMod;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;

/**
 * 1단계 기능 블록 3종. 우클릭하면 각 GUI가 열립니다 (WildRpgEvents 참고).
 * - 상점 블록 (떠돌이 상인 NPC는 아트가 나오면 추가)
 * - 의뢰 게시판
 * - 대장간 모루
 */
public final class ModBlocks {
	public static final Block MARKET_STALL = register("market_stall", SoundType.WOOD);
	public static final Block QUEST_BOARD = register("quest_board", SoundType.WOOD);
	public static final Block FORGE_ANVIL = register("forge_anvil", SoundType.ANVIL);
	/** 2단계 감정사 책상 (감정사 NPC 대신). */
	public static final Block APPRAISER_DESK = register("appraiser_desk", SoundType.WOOD);

	/** 은행 금고: 예금·출금 화면. */
	public static final Block BANK_VAULT = register("bank_vault", SoundType.METAL);
	/** 옷장 거울: U 키 옷장 화면. */
	public static final Block WARDROBE_MIRROR = register("wardrobe_mirror", SoundType.WOOD);
	/** 던전 게이트: 던전 입장 (던전 작업에서 연결). */
	public static final Block DUNGEON_GATE = register("dungeon_gate", SoundType.STONE);

	private ModBlocks() {
	}

	private static Block register(String path, SoundType sound) {
		Identifier id = WildRpgMod.id(path);
		ResourceKey<Block> blockKey = ResourceKey.create(Registries.BLOCK, id);
		Block block = new Block(BlockBehaviour.Properties.of().setId(blockKey).strength(2.5F).sound(sound));
		Registry.register(BuiltInRegistries.BLOCK, id, block);

		ResourceKey<Item> itemKey = ResourceKey.create(Registries.ITEM, id);
		Registry.register(BuiltInRegistries.ITEM, id, new BlockItem(block, new Item.Properties().setId(itemKey).useBlockDescriptionPrefix()));
		return block;
	}

	public static void init() {
	}
}
