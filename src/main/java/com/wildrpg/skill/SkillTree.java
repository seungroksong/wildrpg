package com.wildrpg.skill;

import java.util.List;
import java.util.Optional;

/**
 * 2단계 모험 스킬 트리 (기획서 8절). 4계열 × (일반 스킬 3 + 궁극 1).
 * 모험 레벨이 오를 때마다 스킬 포인트 1개 (레벨 1 = 0개, 레벨 30 = 29개).
 * 같은 계열에 포인트를 required 개 이상 넣어야 그 스킬을 배울 수 있고, 궁극은 6개가 필요합니다.
 * 효과 수치는 SkillEffects 에서 rank 를 곱해 씁니다.
 */
public final class SkillTree {
	public static final List<String> BRANCHES = List.of("warrior", "hunter", "miner", "explorer");
	public static final int ULTIMATE_REQUIRED = 6;

	public record Skill(String id, String branch, int maxRank, int required, boolean ultimate) {
		public String nameKey() {
			return "skill.wildrpg." + id;
		}

		public String descKey() {
			return "skill.wildrpg." + id + ".desc";
		}
	}

	public static final List<Skill> SKILLS = List.of(
			// 전사: 최대 체력, 근접 피해, 방어, 궁극 = 방패 막기 충격파
			new Skill("vitality", "warrior", 2, 0, false),
			new Skill("might", "warrior", 2, 1, false),
			new Skill("iron_skin", "warrior", 3, 2, false),
			new Skill("shockwave", "warrior", 1, ULTIMATE_REQUIRED, true),
			// 사냥꾼: 활 피해, 화살 회수, 몹 코인, 궁극 = 사냥 표식
			new Skill("archery", "hunter", 3, 0, false),
			new Skill("recovery", "hunter", 2, 1, false),
			new Skill("bounty", "hunter", 2, 2, false),
			new Skill("hunters_mark", "hunter", 1, ULTIMATE_REQUIRED, true),
			// 광부: 채굴 속도, 광석 2배, 광석 코인, 궁극 = 지하 야간 투시
			new Skill("haste", "miner", 3, 0, false),
			new Skill("double_ore", "miner", 2, 1, false),
			new Skill("prospector", "miner", 2, 2, false),
			new Skill("deep_sight", "miner", 1, ULTIMATE_REQUIRED, true),
			// 탐험가: 이동 속도, 낙하 피해 감소, 굶주림 감소, 궁극 = 질풍 걸음
			new Skill("swift", "explorer", 2, 0, false),
			new Skill("feather_fall", "explorer", 2, 1, false),
			new Skill("hearty", "explorer", 2, 2, false),
			new Skill("wind_stride", "explorer", 1, ULTIMATE_REQUIRED, true)
	);

	private SkillTree() {
	}

	public static Optional<Skill> find(String id) {
		return SKILLS.stream().filter(s -> s.id().equals(id)).findFirst();
	}
}
