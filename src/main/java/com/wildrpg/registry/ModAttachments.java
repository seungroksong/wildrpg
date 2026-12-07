package com.wildrpg.registry;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import com.wildrpg.WildRpgMod;
import com.wildrpg.data.PlayerRpgData;
import java.util.List;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.core.GlobalPos;
import net.minecraft.world.item.ItemStack;

public final class ModAttachments {
	/** 코인·레벨·의뢰 등 핵심 데이터. 사망해도 유지, 본인 클라이언트에 자동 동기화. */
	public static final AttachmentType<PlayerRpgData> RPG = AttachmentRegistry.create(
			WildRpgMod.id("rpg"),
			builder -> builder
					.initializer(() -> PlayerRpgData.EMPTY)
					.persistent(PlayerRpgData.CODEC)
					.copyOnDeath()
					.syncWith(PlayerRpgData.STREAM_CODEC, AttachmentSyncPredicate.targetOnly())
	);

	/** 오늘 탐험한 청크 목록 (미답지 개척 의뢰용). 서버 전용. */
	public static final AttachmentType<ExploreLog> EXPLORE_LOG = AttachmentRegistry.create(
			WildRpgMod.id("explore_log"),
			builder -> builder
					.initializer(() -> ExploreLog.EMPTY)
					.persistent(ExploreLog.CODEC)
					.copyOnDeath()
	);

	/** 영혼 보호 서약으로 지킨 인벤토리. 리스폰 때 돌려주고 비웁니다. */
	public static final AttachmentType<List<ItemStack>> SOUL_STASH = AttachmentRegistry.createPersistent(
			WildRpgMod.id("soul_stash"),
			ItemStack.OPTIONAL_CODEC.listOf()
	);

	/** 청크 단위: 플레이어가 직접 설치한 광석 좌표 (BlockPos.asLong). 채굴 코인 어뷰징 방지. */
	public static final AttachmentType<List<Long>> PLACED_ORES = AttachmentRegistry.createPersistent(
			WildRpgMod.id("placed_ores"),
			Codec.LONG.listOf()
	);

	/** /lobby 를 쓴 자리. 로비 차원문으로 나가면 여기로 돌아갑니다. */
	public static final AttachmentType<GlobalPos> LOBBY_RETURN = AttachmentRegistry.create(
			WildRpgMod.id("lobby_return"),
			builder -> builder.persistent(GlobalPos.CODEC).copyOnDeath()
	);

	/** 처음 접속해서 로비를 한 번 거쳤는지. */
	public static final AttachmentType<Boolean> LOBBY_SEEN = AttachmentRegistry.create(
			WildRpgMod.id("lobby_seen"),
			builder -> builder.persistent(Codec.BOOL).copyOnDeath()
	);

	private ModAttachments() {
	}

	public static void init() {
	}

	public record ExploreLog(long day, List<Long> chunks) {
		public static final ExploreLog EMPTY = new ExploreLog(-1, List.of());
		public static final Codec<ExploreLog> CODEC = RecordCodecBuilder.create(i -> i.group(
				Codec.LONG.fieldOf("day").forGetter(ExploreLog::day),
				Codec.LONG.listOf().fieldOf("chunks").forGetter(ExploreLog::chunks)
		).apply(i, ExploreLog::new));
	}
}
