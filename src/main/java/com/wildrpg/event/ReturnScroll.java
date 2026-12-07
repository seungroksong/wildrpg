package com.wildrpg.event;

import com.wildrpg.economy.RpgState;
import com.wildrpg.registry.ModSounds;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/** 귀환 두루마리: 3초 동안 움직이지 않으면 침대(스폰 지점)로 이동합니다. */
final class ReturnScroll {
	private static final int CAST_TICKS = 60;
	private static final Map<UUID, Cast> CASTING = new HashMap<>();

	private ReturnScroll() {
	}

	private record Cast(int startTick, Vec3 origin) {
	}

	static void start(ServerPlayer player, ItemStack stack) {
		if (CASTING.containsKey(player.getUUID())) {
			return;
		}
		BlockPos target = RespawnHelper.respawnPos(player);
		if (target == null) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.return.no_bed").withStyle(ChatFormatting.RED));
			return;
		}
		stack.shrink(1);
		CASTING.put(player.getUUID(), new Cast(player.level().getServer().getTickCount(), player.position()));
		RpgState.playSound(player, ModSounds.SCROLL_RETURN, 0.8F, 1.0F);
		player.sendSystemMessage(Component.translatable("message.wildrpg.return.casting").withStyle(ChatFormatting.AQUA));
	}

	static void tick(MinecraftServer server) {
		if (CASTING.isEmpty()) {
			return;
		}
		Iterator<Map.Entry<UUID, Cast>> it = CASTING.entrySet().iterator();
		while (it.hasNext()) {
			Map.Entry<UUID, Cast> entry = it.next();
			ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());
			if (player == null || !player.isAlive()) {
				it.remove();
				continue;
			}
			Cast cast = entry.getValue();
			if (player.position().distanceToSqr(cast.origin()) > 0.25) {
				it.remove();
				player.sendSystemMessage(Component.translatable("message.wildrpg.return.cancelled").withStyle(ChatFormatting.GRAY));
				continue;
			}
			if (server.getTickCount() - cast.startTick() >= CAST_TICKS) {
				it.remove();
				BlockPos target = RespawnHelper.respawnPos(player);
				if (target == null) {
					player.sendSystemMessage(Component.translatable("message.wildrpg.return.no_bed").withStyle(ChatFormatting.RED));
					continue;
				}
				player.teleportTo(target.getX() + 0.5, target.getY() + 1.0, target.getZ() + 0.5);
				RpgState.playSound(player, ModSounds.SCROLL_RETURN, 1.0F, 1.2F);
			}
		}
	}
}
