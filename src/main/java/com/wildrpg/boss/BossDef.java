package com.wildrpg.boss;

import java.util.List;
import net.minecraft.world.BossEvent;

/**
 * 보스 한 종의 전투 사양 (기획서 9-3절 표를 그대로 옮긴 것).
 *
 * @param id           엔티티 id 경로 (wildrpg:id) — 보상 표의 entity_id 와 같음
 * @param rewardId     처치 보상을 줄 보스 id (쌍둥이는 둘 다 nebula_eclipse_twins)
 * @param base         바닐라 뼈대
 * @param power        패턴 기본 피해
 * @param tint         렌더러 색 (0xRRGGBB)
 * @param phase2       2페이즈 시작 체력 비율 (없으면 0)
 * @param phase3       3페이즈 시작 체력 비율 (없으면 0)
 * @param patterns     패턴 목록 (각 패턴은 등장 페이즈를 가짐)
 * @param gimmick      기믹 종류와 시작 페이즈
 * @param ultimate     안전지대 즉사기 (없으면 null)
 */
public record BossDef(
		String id,
		String rewardId,
		Base base,
		double hp,
		double armor,
		double speed,
		double scale,
		float power,
		int tint,
		BossEvent.BossBarColor barColor,
		int enrageTicks,
		float phase2,
		float phase3,
		Theme theme,
		List<Pat> patterns,
		Gimmick gimmick,
		Ultimate ultimate
) {
	public enum Base { GOLEM, EVOKER, SPIDER, WITHER_SKELETON, WITCH, HUSK, ELDER_GUARDIAN, VEX, SKELETON, VINDICATOR, STRAY }

	/** 파티클·효과 테마. */
	public enum Theme { MOSS, FROST, LAVA, VOID, SWAMP, SAND, DEEP, SOUL, STORM, BONE, BLOOD, NEBULA, ECLIPSE }

	public enum Kind {
		SLAM, MARKS, POOL, LINE, CHARGE, CROSS, PULL_SLAM, SPIKE_LINE, BLINK, BLINK_BEHIND, VORTEX,
		LIGHTNING, BURROW, GRAVITY, HUNT_MARK, DARKNESS, GUST, BATS, DECOYS, SUMMON
	}

	/** 패턴 하나. size = 반지름이나 길이, count = 개수. phase = 이 페이즈부터 사용. */
	public record Pat(Kind kind, int phase, float size, int count) {
	}

	public enum GimmickKind { NONE, CORES, SEALS, VENTS, ADDS_SHIELD, LANTERNS, RODS, TWINS }

	/** addType: 졸개 엔티티 id (ADDS_SHIELD). count: 블록/졸개 수. */
	public record Gimmick(GimmickKind kind, int phase, int count, String addType) {
		public static final Gimmick NONE = new Gimmick(GimmickKind.NONE, 99, 0, "");
	}

	/** 안전지대 즉사기: phase 부터 interval 틱마다, 안전 원 safeCount 개. */
	public record Ultimate(int phase, int interval, int safeCount) {
	}
}
