package com.wildrpg.registry;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import com.wildrpg.WildRpgMod;
import com.wildrpg.data.CollectionData;
import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.data.SkillData;
import com.wildrpg.lobby.LobbyManager;
import java.util.List;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.network.codec.ByteBufCodecs;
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

	/** 배운 스킬 (2단계). 사망해도 유지, 본인 클라이언트에 동기화. */
	public static final AttachmentType<SkillData> SKILLS = AttachmentRegistry.create(
			WildRpgMod.id("skills"),
			builder -> builder
					.initializer(() -> SkillData.EMPTY)
					.persistent(SkillData.CODEC)
					.copyOnDeath()
					.syncWith(SkillData.STREAM_CODEC, AttachmentSyncPredicate.targetOnly())
	);

	/** 탈것·펫·꾸미기 수집과 착용 (4단계). 서버 전용, 화면은 JSON 으로 받음. */
	public static final AttachmentType<CollectionData> COLLECTION = AttachmentRegistry.create(
			WildRpgMod.id("collection"),
			builder -> builder.initializer(() -> CollectionData.EMPTY).persistent(CollectionData.CODEC).copyOnDeath()
	);

	/** 지금 입고 있는 착용 꾸미기와 무기 스킨 id. 모든 클라이언트에 동기화됨 (CosmeticEffects 가 채움). */
	public static final AttachmentType<List<String>> WORN = AttachmentRegistry.create(
			WildRpgMod.id("worn"),
			builder -> builder
					.initializer(List::of)
					.syncWith(ByteBufCodecs.STRING_UTF8.apply(ByteBufCodecs.list()), AttachmentSyncPredicate.all())
	);

	/** 거신의 포자 심장을 먹었는지 (3단계). */
	public static final AttachmentType<Boolean> SPORE_HEART = AttachmentRegistry.create(
			WildRpgMod.id("spore_heart"),
			builder -> builder.persistent(Codec.BOOL).copyOnDeath()
	);

	/** 던전 클리어 횟수. */
	public static final AttachmentType<Integer> DUNGEON_CLEARS = AttachmentRegistry.create(
			WildRpgMod.id("dungeon_clears"),
			builder -> builder.persistent(Codec.INT).copyOnDeath()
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

	/** 로비에 들어오기 직전 위치. /lobby 로 돌아갈 때 씁니다. */
	public static final AttachmentType<LobbyManager.ReturnPoint> LOBBY_RETURN = AttachmentRegistry.create(
			WildRpgMod.id("lobby_return"),
			builder -> builder
					.persistent(LobbyManager.ReturnPoint.CODEC)
					.copyOnDeath()
	);

	/** 은행 계좌 (잔액, 마지막으로 이자를 계산한 게임 날짜). 사망해도 유지, 서버 전용. */
	public static final AttachmentType<BankAccount> BANK = AttachmentRegistry.create(
			WildRpgMod.id("bank"),
			builder -> builder.initializer(() -> BankAccount.EMPTY).persistent(BankAccount.CODEC).copyOnDeath()
	);

	/** 도감: 몹·보스 처치 수, 보스 첫 처치 날짜, 받은 처치 보상. 사망해도 유지, 서버 전용. */
	public static final AttachmentType<CodexData> CODEX = AttachmentRegistry.create(
			WildRpgMod.id("codex"),
			builder -> builder.initializer(() -> CodexData.EMPTY).persistent(CodexData.CODEC).copyOnDeath()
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

	public record BankAccount(long balance, long lastDay) {
		public static final BankAccount EMPTY = new BankAccount(0, -1);
		public static final Codec<BankAccount> CODEC = RecordCodecBuilder.create(i -> i.group(
				Codec.LONG.fieldOf("balance").forGetter(BankAccount::balance),
				Codec.LONG.fieldOf("last_day").forGetter(BankAccount::lastDay)
		).apply(i, BankAccount::new));
	}

	public record CodexData(java.util.Map<String, Integer> kills, java.util.Map<String, String> firstKill, List<String> claimed) {
		public static final CodexData EMPTY = new CodexData(java.util.Map.of(), java.util.Map.of(), List.of());
		public static final Codec<CodexData> CODEC = RecordCodecBuilder.create(i -> i.group(
				Codec.unboundedMap(Codec.STRING, Codec.INT).optionalFieldOf("kills", java.util.Map.of()).forGetter(CodexData::kills),
				Codec.unboundedMap(Codec.STRING, Codec.STRING).optionalFieldOf("first_kill", java.util.Map.of()).forGetter(CodexData::firstKill),
				Codec.STRING.listOf().optionalFieldOf("claimed", List.of()).forGetter(CodexData::claimed)
		).apply(i, CodexData::new));
	}
}
