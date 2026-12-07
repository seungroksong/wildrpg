package com.wildrpg.event;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;

/**
 * 플레이어의 침대(리스폰) 위치. 마인크래프트 버전마다 이 API 이름이 자주 바뀌어서 한 곳에 모았습니다.
 * 같은 차원에 저장된 리스폰 지점이 없으면 null.
 */
final class RespawnHelper {
	private RespawnHelper() {
	}

	static BlockPos respawnPos(ServerPlayer player) {
		ServerPlayer.RespawnConfig config = player.getRespawnConfig();
		if (config == null) {
			return null;
		}
		if (config.respawnData().dimension() != player.level().dimension()) {
			return null;
		}
		return config.respawnData().pos();
	}
}
