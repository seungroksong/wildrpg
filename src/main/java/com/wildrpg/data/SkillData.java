package com.wildrpg.data;

import com.mojang.serialization.Codec;
import com.wildrpg.skill.SkillTree;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/** 배운 스킬과 단계 (스킬 id → rank). 플레이어 Data Attachment 로 저장·동기화됩니다. */
public record SkillData(Map<String, Integer> ranks) {
	public static final SkillData EMPTY = new SkillData(Map.of());

	public static final Codec<SkillData> CODEC = Codec.unboundedMap(Codec.STRING, Codec.INT)
			.xmap(SkillData::new, SkillData::ranks);
	public static final StreamCodec<RegistryFriendlyByteBuf, SkillData> STREAM_CODEC = ByteBufCodecs.fromCodecWithRegistries(CODEC);

	public int rank(String id) {
		return ranks.getOrDefault(id, 0);
	}

	public int spent() {
		return ranks.values().stream().mapToInt(Integer::intValue).sum();
	}

	public int spentIn(String branch) {
		return SkillTree.SKILLS.stream().filter(s -> s.branch().equals(branch)).mapToInt(s -> rank(s.id())).sum();
	}

	public SkillData withRank(String id, int rank) {
		Map<String, Integer> next = new HashMap<>(ranks);
		next.put(id, rank);
		return new SkillData(Map.copyOf(next));
	}

	/** 레벨 1 = 0포인트, 레벨마다 1포인트. */
	public static int totalPoints(int adventureLevel) {
		return Math.max(0, adventureLevel - 1);
	}
}
