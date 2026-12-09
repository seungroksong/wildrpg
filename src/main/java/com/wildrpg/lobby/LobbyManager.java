package com.wildrpg.lobby;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import com.wildrpg.WildRpgMod;
import com.wildrpg.registry.ModAttachments;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.level.portal.TeleportTransition;

/**
 * 로비 차원 (wildrpg:lobby).
 * - 하늘에 떠 있는 섬 마을 하나만 있는 빈 차원입니다. 몹이 나오지 않습니다.
 * - 처음 들어갈 때 구조물 wildrpg:lobby_town 을 한 번 설치합니다 (tools/lobby/build_lobby.py 가 만든 파일).
 * - /lobby 로 오가고, 북쪽 귀환 게이트를 밟아도 원래 있던 곳으로 돌아갑니다.
 *
 * 구조물 좌표와 이 파일의 좌표는 build_lobby.py 의 C=31, TOP=16 을 기준으로 맞춰져 있습니다.
 */
public final class LobbyManager {
	public static final ResourceKey<Level> LOBBY = ResourceKey.create(Registries.DIMENSION, WildRpgMod.id("lobby"));
	private static final Identifier TOWN = WildRpgMod.id("lobby_town");

	/** 섬 윗면 높이 (분수대 바닥). 구조물의 TOP 이 여기에 옵니다. */
	private static final int GROUND_Y = 64;
	private static final int STRUCT_C = 31;
	private static final int STRUCT_TOP = 16;
	private static final BlockPos ORIGIN = new BlockPos(-STRUCT_C, GROUND_Y - STRUCT_TOP, -STRUCT_C);
	/** 이 블록이 비어 있으면 아직 마을이 안 지어진 것 (분수대 바닥 한가운데). */
	private static final BlockPos MARKER = new BlockPos(0, GROUND_Y, 0);
	/** 은행 창구 자리 (build_lobby.py BANK). 여기 금고가 없으면 예전 마을이라 새 판으로 다시 설치. */
	private static final BlockPos BANK_MARKER = new BlockPos(13, GROUND_Y + 1, -14);
	/** 도착 지점: 분수대 남쪽 광장, 북쪽(게이트 방향)을 봄. */
	private static final Vec3 SPAWN = new Vec3(0.5, GROUND_Y + 1, 5.5);
	private static final float SPAWN_YAW = 180.0F;

	/** 귀환 게이트 바닥 (우는 흑요석 3x3). */
	private static final int GATE_X1 = -1, GATE_X2 = 1, GATE_Z1 = -24, GATE_Z2 = -22;

	private LobbyManager() {
	}

	public static boolean inLobby(ServerPlayer player) {
		return player.level().dimension() == LOBBY;
	}

	/** /lobby: 로비 밖이면 로비로, 로비 안이면 원래 자리로. */
	public static void toggle(ServerPlayer player) {
		if (inLobby(player)) {
			leave(player);
		} else {
			enter(player);
		}
	}

	public static void enter(ServerPlayer player) {
		MinecraftServer server = player.level().getServer();
		ServerLevel lobby = server.getLevel(LOBBY);
		if (lobby == null) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.lobby.missing").withStyle(ChatFormatting.RED));
			return;
		}
		if (!ensureBuilt(lobby)) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.lobby.missing").withStyle(ChatFormatting.RED));
			return;
		}
		rememberReturn(player);
		teleport(player, lobby, SPAWN, SPAWN_YAW, 0.0F);
		player.sendSystemMessage(Component.translatable("message.wildrpg.lobby.welcome").withStyle(ChatFormatting.GOLD));
	}

	/** 지금 자리를 로비에서 나갈 때 돌아갈 곳으로 저장. 로비·던전 안이면 예전 자리를 그대로 둠. */
	public static void rememberReturn(ServerPlayer player) {
		var here = player.level().dimension();
		if (here == LOBBY || here == com.wildrpg.dungeon.DungeonService.DUNGEON) {
			return;
		}
		player.setAttached(ModAttachments.LOBBY_RETURN, new ReturnPoint(here.identifier().toString(),
				player.getX(), player.getY(), player.getZ(), player.getYRot(), player.getXRot()));
	}

	/** 던전이 끝났을 때: 돌아갈 곳은 건드리지 않고 로비 광장으로. */
	public static void sendToLobby(ServerPlayer player) {
		ServerLevel lobby = player.level().getServer().getLevel(LOBBY);
		if (lobby != null && ensureBuilt(lobby)) {
			teleport(player, lobby, SPAWN, SPAWN_YAW, 0.0F);
		} else {
			leave(player);
		}
	}

	public static void leave(ServerPlayer player) {
		MinecraftServer server = player.level().getServer();
		ReturnPoint back = player.getAttached(ModAttachments.LOBBY_RETURN);
		player.removeAttached(ModAttachments.LOBBY_RETURN);
		if (back != null) {
			ServerLevel level = server.getLevel(ResourceKey.create(Registries.DIMENSION, Identifier.parse(back.dimension())));
			if (level != null && level.dimension() != LOBBY) {
				teleport(player, level, new Vec3(back.x(), back.y(), back.z()), back.yaw(), back.pitch());
				return;
			}
		}
		// 저장된 자리가 없으면 오버월드 (0, 0) 지면 위로.
		ServerLevel overworld = server.overworld();
		int y = overworld.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, 0, 0);
		teleport(player, overworld, new Vec3(0.5, y + 0.1, 0.5), player.getYRot(), 0.0F);
	}

	/** 마을이 없으면 설치. 성공(이미 있음 포함)하면 true. */
	public static boolean ensureBuilt(ServerLevel lobby) {
		if (!lobby.getBlockState(MARKER).isAir() && lobby.getBlockState(BANK_MARKER).is(com.wildrpg.registry.ModBlocks.BANK_VAULT)) {
			return true;
		}
		Optional<StructureTemplate> template = lobby.getStructureTemplateManager().get(TOWN);
		if (template.isEmpty()) {
			WildRpgMod.LOGGER.error("Lobby structure {} not found", TOWN);
			return false;
		}
		template.get().placeInWorld(lobby, ORIGIN, ORIGIN, new StructurePlaceSettings(), lobby.getRandom(), 2);
		WildRpgMod.LOGGER.info("Lobby town placed at {}", ORIGIN);
		return true;
	}

	/** 매 틱: 게이트 밟기, 섬 밖으로 떨어지기. */
	public static void tick(MinecraftServer server) {
		ServerLevel lobby = server.getLevel(LOBBY);
		if (lobby == null) {
			return;
		}
		// 복사본으로 돌림: 게이트로 나가면 그 사람이 lobby.players() 에서 빠져서 원본을 돌리면 충돌
		for (ServerPlayer player : java.util.List.copyOf(lobby.players())) {
			if (player.isSpectator()) {
				continue;
			}
			if (player.getY() < GROUND_Y - 40) {
				player.resetFallDistance();
				teleport(player, lobby, SPAWN, SPAWN_YAW, 0.0F);
				continue;
			}
			BlockPos feet = player.blockPosition();
			if (feet.getX() >= GATE_X1 && feet.getX() <= GATE_X2 && feet.getZ() >= GATE_Z1 && feet.getZ() <= GATE_Z2
					&& feet.getY() >= GROUND_Y + 1 && feet.getY() <= GROUND_Y + 3) {
				leave(player);
			}
		}
	}

	private static void teleport(ServerPlayer player, ServerLevel level, Vec3 pos, float yaw, float pitch) {
		player.teleport(new TeleportTransition(level, pos, Vec3.ZERO, yaw, pitch, TeleportTransition.DO_NOTHING));
		level.playSound(null, pos.x, pos.y, pos.z, SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 0.6F, 1.2F);
	}

	/** 로비에 들어오기 직전 위치. */
	public record ReturnPoint(String dimension, double x, double y, double z, float yaw, float pitch) {
		public static final Codec<ReturnPoint> CODEC = RecordCodecBuilder.create(i -> i.group(
				Codec.STRING.fieldOf("dimension").forGetter(ReturnPoint::dimension),
				Codec.DOUBLE.fieldOf("x").forGetter(ReturnPoint::x),
				Codec.DOUBLE.fieldOf("y").forGetter(ReturnPoint::y),
				Codec.DOUBLE.fieldOf("z").forGetter(ReturnPoint::z),
				Codec.FLOAT.fieldOf("yaw").forGetter(ReturnPoint::yaw),
				Codec.FLOAT.fieldOf("pitch").forGetter(ReturnPoint::pitch)
		).apply(i, ReturnPoint::new));
	}
}
