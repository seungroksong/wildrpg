package com.wildrpg.boss;

import static com.wildrpg.boss.BossDef.Kind.*;

import com.wildrpg.boss.BossDef.Base;
import com.wildrpg.boss.BossDef.Gimmick;
import com.wildrpg.boss.BossDef.GimmickKind;
import com.wildrpg.boss.BossDef.Pat;
import com.wildrpg.boss.BossDef.Theme;
import com.wildrpg.boss.BossDef.Ultimate;
import java.util.List;
import java.util.Optional;
import net.minecraft.world.BossEvent.BossBarColor;

/** 보스 12종(+쌍둥이 한 쪽) 사양. 숫자는 기획서 9-3절 표와 같습니다. */
public final class BossDefs {
	private static final int MIN = 1200;

	public static final List<BossDef> ALL = List.of(
			new BossDef("moss_colossus", "moss_colossus", Base.GOLEM, 300, 6, 0.25, 1.7, 9, 0x7FB04A, BossBarColor.GREEN,
					5 * MIN, 0.60F, 0, Theme.MOSS,
					List.of(new Pat(SLAM, 1, 5, 1), new Pat(MARKS, 1, 2.5F, 1), new Pat(PULL_SLAM, 1, 5, 1),
							new Pat(LINE, 2, 16, 1)),
					new Gimmick(GimmickKind.CORES, 2, 3, ""), null),
			new BossDef("frost_lich", "frost_lich", Base.EVOKER, 450, 4, 0.32, 1.3, 11, 0x9ADCF5, BossBarColor.BLUE,
					5 * MIN, 0.66F, 0.33F, Theme.FROST,
					List.of(new Pat(SPIKE_LINE, 1, 16, 8), new Pat(MARKS, 1, 3, 2), new Pat(BLINK, 1, 3, 1),
							new Pat(DECOYS, 2, 0, 2)),
					Gimmick.NONE, new Ultimate(3, 500, 2)),
			new BossDef("basalt_scorpion", "basalt_scorpion", Base.SPIDER, 650, 10, 0.34, 2.2, 14, 0x5A3A34, BossBarColor.RED,
					11 * MIN / 2, 0.66F, 0.33F, Theme.LAVA,
					List.of(new Pat(CHARGE, 1, 18, 1), new Pat(SLAM, 1, 5, 1), new Pat(MARKS, 1, 2.5F, 1),
							new Pat(POOL, 2, 3, 2), new Pat(BURROW, 2, 3, 1)),
					new Gimmick(GimmickKind.VENTS, 3, 4, ""), null),
			new BossDef("end_rift_knight", "end_rift_knight", Base.WITHER_SKELETON, 900, 14, 0.33, 1.6, 18, 0x6B3FA0, BossBarColor.PURPLE,
					6 * MIN, 0.50F, 0.25F, Theme.VOID,
					List.of(new Pat(LINE, 1, 20, 1), new Pat(CROSS, 1, 14, 1), new Pat(BLINK_BEHIND, 1, 3, 1),
							new Pat(GRAVITY, 2, 0, 1), new Pat(MARKS, 2, 3, 2)),
					new Gimmick(GimmickKind.SEALS, 3, 3, ""), new Ultimate(3, 600, 1)),
			new BossDef("cauldron_witch", "cauldron_witch", Base.WITCH, 350, 4, 0.3, 1.4, 9, 0x5E7A3A, BossBarColor.GREEN,
					5 * MIN, 0.50F, 0, Theme.SWAMP,
					List.of(new Pat(POOL, 1, 3, 2), new Pat(BATS, 1, 0, 6)),
					new Gimmick(GimmickKind.ADDS_SHIELD, 2, 4, "minecraft:zombie"), null),
			new BossDef("sandstorm_pharaoh", "sandstorm_pharaoh", Base.HUSK, 500, 8, 0.28, 1.5, 11, 0xD9B45A, BossBarColor.YELLOW,
					5 * MIN, 0.50F, 0, Theme.SAND,
					List.of(new Pat(VORTEX, 1, 14, 1), new Pat(MARKS, 1, 3, 1), new Pat(LINE, 1, 18, 1)),
					new Gimmick(GimmickKind.ADDS_SHIELD, 2, 3, "minecraft:husk"), new Ultimate(2, 500, 2)),
			new BossDef("prismarine_kraken", "prismarine_kraken", Base.ELDER_GUARDIAN, 550, 8, 0.4, 1.4, 11, 0x4FA89A, BossBarColor.BLUE,
					5 * MIN, 0.50F, 0, Theme.DEEP,
					List.of(new Pat(VORTEX, 1, 16, 1), new Pat(MARKS, 1, 3, 3)),
					Gimmick.NONE, new Ultimate(2, 500, 2)),
			new BossDef("lantern_wraith", "lantern_wraith", Base.VEX, 400, 4, 0.6, 3.0, 9, 0x6FE3E0, BossBarColor.BLUE,
					5 * MIN, 0.50F, 0, Theme.SOUL,
					List.of(new Pat(DARKNESS, 1, 0, 1), new Pat(MARKS, 1, 3, 2), new Pat(LINE, 1, 16, 1)),
					new Gimmick(GimmickKind.LANTERNS, 2, 3, ""), null),
			new BossDef("tempest_colossus", "tempest_colossus", Base.GOLEM, 700, 10, 0.25, 2.4, 14, 0x5FB3B3, BossBarColor.WHITE,
					11 * MIN / 2, 0.50F, 0, Theme.STORM,
					List.of(new Pat(LIGHTNING, 1, 2.5F, 4), new Pat(GUST, 1, 16, 1), new Pat(SLAM, 1, 6, 1)),
					new Gimmick(GimmickKind.RODS, 2, 2, ""), new Ultimate(2, 600, 2)),
			new BossDef("deepslate_skeleton_lord", "deepslate_skeleton_lord", Base.SKELETON, 750, 10, 0.28, 1.7, 14, 0x4A4A55, BossBarColor.WHITE,
					11 * MIN / 2, 0.50F, 0, Theme.BONE,
					List.of(new Pat(MARKS, 1, 2.5F, 4), new Pat(LINE, 1, 18, 1), new Pat(SUMMON, 1, 0, 4)),
					new Gimmick(GimmickKind.ADDS_SHIELD, 1, 5, "minecraft:skeleton"), null),
			new BossDef("blood_moon_hunter", "blood_moon_hunter", Base.VINDICATOR, 550, 6, 0.38, 1.2, 12, 0x8E1B1B, BossBarColor.RED,
					5 * MIN, 0.50F, 0, Theme.BLOOD,
					List.of(new Pat(BLINK_BEHIND, 1, 3, 1), new Pat(CHARGE, 1, 16, 1), new Pat(HUNT_MARK, 2, 3, 2)),
					Gimmick.NONE, null),
			new BossDef("nebula_eclipse_twins", "nebula_eclipse_twins", Base.STRAY, 600, 12, 0.32, 1.4, 16, 0xD8DCF0, BossBarColor.PINK,
					6 * MIN, 0, 0, Theme.NEBULA,
					List.of(new Pat(MARKS, 1, 3, 4), new Pat(BLINK, 1, 3, 1)),
					new Gimmick(GimmickKind.TWINS, 1, 0, ""), new Ultimate(1, 800, 1)),
			new BossDef("eclipse_twin", "nebula_eclipse_twins", Base.WITHER_SKELETON, 600, 12, 0.32, 1.4, 16, 0x2A2438, BossBarColor.PURPLE,
					6 * MIN, 0, 0, Theme.ECLIPSE,
					List.of(new Pat(LINE, 1, 20, 1), new Pat(CROSS, 1, 14, 1)),
					new Gimmick(GimmickKind.TWINS, 1, 0, ""), null)
	);

	private BossDefs() {
	}

	public static Optional<BossDef> find(String id) {
		return ALL.stream().filter(d -> d.id().equals(id)).findFirst();
	}
}
