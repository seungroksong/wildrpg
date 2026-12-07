package com.wildrpg.lobby;

import static net.minecraft.commands.Commands.literal;

import com.wildrpg.WildRpgMod;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModBlocks;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.WallSignBlock;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.entity.SignTextSlot;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * 로비: 허공에 떠 있는 광장 차원(wildrpg:lobby). 상점·대장간·의뢰 게시판과 야생으로 가는 차원문이 있습니다.
 * - 처음 접속하면 로비에서 시작, 언제든 /lobby 로 돌아옴
 * - 북쪽 차원문으로 들어가면 /lobby 를 쓴 자리(없으면 월드 스폰)로 나감
 * - 로비 안에서는 블록을 부수거나 놓을 수 없고(크리에이티브 제외) 피해를 받지 않음
 * 건물은 서버가 처음 켜질 때 코드로 한 번 지어지고, /rpg admin rebuildlobby 로 다시 지을 수 있습니다.
 */
public final class Lobby {
	public static final ResourceKey<Level> LEVEL = ResourceKey.create(Registries.DIMENSION, WildRpgMod.id("lobby"));

	private static final int Y = 64; // 바닥 높이
	private static final int R = 15; // 광장 반지름 (31x31)
	private static final BlockPos SPAWN = new BlockPos(0, Y + 1, 5);
	private static final float SPAWN_YAW = 180.0F; // 북쪽(차원문)을 바라봄

	private static final Set<UUID> FIRST_JOIN = new HashSet<>();

	private Lobby() {
	}

	public static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			ServerLevel lobby = server.getLevel(LEVEL);
			if (lobby != null && lobby.getBlockState(new BlockPos(0, Y, 0)).isAir()) {
				build(lobby);
			}
		});
		ServerPlayerEvents.JOIN.register(player -> {
			if (!player.getAttachedOrElse(ModAttachments.LOBBY_SEEN, false)) {
				FIRST_JOIN.add(player.getUUID()); // 접속 처리가 끝난 다음 틱에 옮깁니다
			}
		});
		ServerTickEvents.END_SERVER_TICK.register(Lobby::tick);
		PlayerBlockBreakEvents.BEFORE.register((level, player, pos, state, blockEntity) -> !isProtected(level, player));
		// WildRpgEvents 의 상점·의뢰·모루 우클릭이 먼저 등록돼 있어서 그 블록들은 그대로 열립니다.
		UseBlockCallback.EVENT.register((player, level, hand, hit) ->
				isProtected(level, player) ? InteractionResult.FAIL : InteractionResult.PASS);
		ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) ->
				!(entity instanceof ServerPlayer && entity.level().dimension() == LEVEL));
		CommandRegistrationCallback.EVENT.register((dispatcher, buildContext, selection) ->
				dispatcher.register(literal("lobby").executes(ctx -> {
					toLobby(ctx.getSource().getPlayerOrException());
					return 1;
				})));
	}

	private static boolean isProtected(Level level, Player player) {
		return level.dimension() == LEVEL && !player.isCreative();
	}

	private static void tick(MinecraftServer server) {
		if (!FIRST_JOIN.isEmpty()) {
			for (UUID id : FIRST_JOIN) {
				ServerPlayer player = server.getPlayerList().getPlayer(id);
				if (player != null) {
					player.setAttached(ModAttachments.LOBBY_SEEN, true);
					toLobby(player);
				}
			}
			FIRST_JOIN.clear();
		}
		ServerLevel lobby = server.getLevel(LEVEL);
		if (lobby == null) {
			return;
		}
		for (ServerPlayer player : List.copyOf(lobby.players())) {
			BlockPos p = player.blockPosition();
			if (inGate(p)) {
				toWild(player);
			} else if (p.getY() < Y - 16) {
				teleport(player, lobby, SPAWN, SPAWN_YAW); // 광장 밖으로 떨어지면 다시 광장으로
			}
		}
	}

	/** 차원문 안쪽 3x4 공간. */
	private static boolean inGate(BlockPos p) {
		return p.getZ() == -R && Math.abs(p.getX()) <= 1 && p.getY() > Y && p.getY() <= Y + 4;
	}

	public static void toLobby(ServerPlayer player) {
		ServerLevel lobby = player.level().getServer().getLevel(LEVEL);
		if (lobby == null) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.lobby.missing").withStyle(ChatFormatting.RED));
			return;
		}
		if (player.level().dimension() != LEVEL) {
			player.setAttached(ModAttachments.LOBBY_RETURN, GlobalPos.of(player.level().dimension(), player.blockPosition()));
		}
		teleport(player, lobby, SPAWN, SPAWN_YAW);
		player.sendSystemMessage(Component.translatable("message.wildrpg.lobby.welcome").withStyle(ChatFormatting.GOLD));
	}

	private static void toWild(ServerPlayer player) {
		MinecraftServer server = player.level().getServer();
		GlobalPos back = player.removeAttached(ModAttachments.LOBBY_RETURN);
		ServerLevel level = back == null ? null : server.getLevel(back.dimension());
		BlockPos pos;
		if (level != null) {
			pos = back.pos();
		} else {
			level = server.overworld();
			pos = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, level.getRespawnData().pos());
		}
		teleport(player, level, pos, player.getYRot());
		player.sendSystemMessage(Component.translatable("message.wildrpg.lobby.to_wild").withStyle(ChatFormatting.GREEN));
	}

	private static void teleport(ServerPlayer player, ServerLevel level, BlockPos pos, float yaw) {
		player.teleportTo(level, pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, Set.of(), yaw, 0.0F, false);
	}

	// ---------- 건물 ----------

	/** 광장 주변을 비우고 처음부터 다시 짓습니다. */
	public static void rebuild(MinecraftServer server) {
		ServerLevel lobby = server.getLevel(LEVEL);
		if (lobby == null) {
			return;
		}
		for (BlockPos pos : BlockPos.betweenClosed(-R - 3, Y - 2, -R - 3, R + 3, Y + 10, R + 3)) {
			lobby.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		}
		build(lobby);
	}

	private static void build(ServerLevel level) {
		List<BlockPos> connectables = new ArrayList<>();

		// 바닥: 테두리 석재 벽돌, 가운데 십자 길, 4칸마다 바다 랜턴(밤에도 밝게)
		for (int x = -R; x <= R; x++) {
			for (int z = -R; z <= R; z++) {
				boolean edge = Math.abs(x) == R || Math.abs(z) == R;
				Block floor;
				if (edge) {
					floor = Blocks.STONE_BRICKS;
				} else if (x % 4 == 0 && z % 4 == 0) {
					floor = Blocks.SEA_LANTERN;
				} else if (Math.abs(x) <= 1 || Math.abs(z) <= 1) {
					floor = Blocks.SMOOTH_STONE;
				} else {
					floor = Blocks.POLISHED_ANDESITE;
				}
				set(level, x, Y, z, floor);
				set(level, x, Y - 1, z, Blocks.STONE_BRICKS);
				boolean gateGap = z == -R && Math.abs(x) <= 2;
				if (edge && !gateGap) {
					set(level, x, Y + 1, z, Blocks.STONE_BRICK_WALL);
					connectables.add(new BlockPos(x, Y + 1, z));
					if ((x + z) % 6 == 0) {
						set(level, x, Y + 2, z, Blocks.LANTERN);
					}
				}
			}
		}

		// 가운데 기둥
		set(level, 0, Y + 1, 0, Blocks.CHISELED_STONE_BRICKS);
		set(level, 0, Y + 2, 0, Blocks.LANTERN);

		// 북쪽: 야생으로 가는 차원문 (우는 흑요석 틀 + 보라 유리 막)
		for (int y = Y + 1; y <= Y + 5; y++) {
			set(level, -2, y, -R, Blocks.CRYING_OBSIDIAN);
			set(level, 2, y, -R, Blocks.CRYING_OBSIDIAN);
		}
		for (int x = -2; x <= 2; x++) {
			set(level, x, Y + 5, -R, Blocks.CRYING_OBSIDIAN);
			set(level, x, Y, -R, Blocks.AMETHYST_BLOCK);
		}
		for (int x = -1; x <= 1; x++) {
			for (int y = Y + 1; y <= Y + 4; y++) {
				set(level, x, y, -R - 1, Blocks.STAINED_GLASS.purple());
			}
		}
		sign(level, new BlockPos(0, Y + 5, -R + 1), Blocks.OAK_WALL_SIGN.defaultBlockState().setValue(WallSignBlock.FACING, Direction.SOUTH),
				"sign.wildrpg.lobby.gate", "sign.wildrpg.lobby.gate_sub");

		// 서쪽: 상점 (빨강·하양 천막)
		booth(level, -9, 0, ModBlocks.MARKET_STALL, Blocks.OAK_FENCE, true, Blocks.WOOL.red(), connectables);
		set(level, -11, Y + 1, -2, Blocks.BARREL);
		set(level, -11, Y + 1, 2, Blocks.BARREL);
		sign(level, new BlockPos(-7, Y + 1, -2), standingSign(12), "sign.wildrpg.lobby.shop", "sign.wildrpg.lobby.click");

		// 동쪽: 대장간 (돌 기둥 + 심층암 지붕)
		booth(level, 9, 0, ModBlocks.FORGE_ANVIL, Blocks.COBBLESTONE_WALL, false, Blocks.DEEPSLATE_TILES, connectables);
		set(level, 11, Y + 1, -2, Blocks.BLAST_FURNACE);
		set(level, 11, Y + 1, 0, Blocks.SMITHING_TABLE);
		set(level, 11, Y + 1, 2, Blocks.LAVA_CAULDRON);
		sign(level, new BlockPos(7, Y + 1, -2), standingSign(4), "sign.wildrpg.lobby.forge", "sign.wildrpg.lobby.forge_sub");

		// 남쪽: 의뢰 게시판 (가문비나무)
		booth(level, 0, 10, ModBlocks.QUEST_BOARD, Blocks.SPRUCE_FENCE, false, Blocks.SPRUCE_PLANKS, connectables);
		set(level, -2, Y + 1, 12, Blocks.BOOKSHELF);
		set(level, 2, Y + 1, 12, Blocks.BOOKSHELF);
		sign(level, new BlockPos(2, Y + 1, 8), standingSign(8), "sign.wildrpg.lobby.quests", "sign.wildrpg.lobby.click");

		// 벽·울타리는 다 놓은 뒤에 이웃과 이어 붙입니다
		for (BlockPos pos : connectables) {
			level.setBlock(pos, Block.updateFromNeighbourShapes(level.getBlockState(pos), level, pos), Block.UPDATE_ALL);
		}
		WildRpgMod.LOGGER.info("WildRPG lobby built");
	}

	/** 3x3 노점: 가운데 기능 블록, 네 귀퉁이 기둥, 지붕, 지붕에 매단 랜턴. */
	private static void booth(ServerLevel level, int cx, int cz, Block feature, Block post, boolean striped, Block roof,
			List<BlockPos> connectables) {
		set(level, cx, Y + 1, cz, feature);
		for (int dx = -1; dx <= 1; dx += 2) {
			for (int dz = -1; dz <= 1; dz += 2) {
				for (int y = Y + 1; y <= Y + 3; y++) {
					set(level, cx + dx, y, cz + dz, post);
					connectables.add(new BlockPos(cx + dx, y, cz + dz));
				}
			}
		}
		for (int dx = -1; dx <= 1; dx++) {
			for (int dz = -1; dz <= 1; dz++) {
				Block b = striped && (dx + dz) % 2 != 0 ? Blocks.WOOL.white() : roof;
				set(level, cx + dx, Y + 4, cz + dz, b);
			}
		}
		level.setBlock(new BlockPos(cx, Y + 3, cz), Blocks.LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, true), Block.UPDATE_ALL);
	}

	private static BlockState standingSign(int rotation) {
		return Blocks.OAK_SIGN.defaultBlockState().setValue(StandingSignBlock.ROTATION, rotation);
	}

	private static void sign(ServerLevel level, BlockPos pos, BlockState state, String titleKey, String subKey) {
		level.setBlock(pos, state, Block.UPDATE_ALL);
		if (level.getBlockEntity(pos) instanceof SignBlockEntity sign) {
			List<Component> lines = List.of(Component.empty(),
					Component.translatable(titleKey).withStyle(ChatFormatting.BOLD),
					Component.translatable(subKey), Component.empty());
			sign.setText(new SignText(lines, lines, DyeColor.YELLOW, true), SignTextSlot.FRONT);
			sign.setWaxed(true);
			level.sendBlockUpdated(pos, state, state, Block.UPDATE_ALL);
		}
	}

	private static void set(ServerLevel level, int x, int y, int z, Block block) {
		level.setBlock(new BlockPos(x, y, z), block.defaultBlockState(), Block.UPDATE_ALL);
	}
}
