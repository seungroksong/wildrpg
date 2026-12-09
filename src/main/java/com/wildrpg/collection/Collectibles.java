package com.wildrpg.collection;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;

/**
 * 4단계 수집품 목록 (기획서 11·12절): 탈것 11, 펫 9, 꾸미기 48.
 * 이름은 lang 의 collect.wildrpg.&lt;id&gt;, 설명은 collect.wildrpg.&lt;id&gt;.desc.
 */
public final class Collectibles {
	public static final String[] TABS = {"mount", "pet", "head", "face", "back", "waist", "aura", "foot", "weapon", "title"};

	/**
	 * @param price    코인 가격 (0 이면 상점 판매 없음)
	 * @param source   shop / limited(주간 한정) / season(겨울) / boss:&lt;보스 id&gt; / all_bosses
	 * @param color    꾸미기 파티클 색 (칭호는 그라데이션 시작색)
	 * @param color2   칭호 그라데이션 끝색
	 * @param particle 꾸미기 파티클 (null 이면 color 의 먼지)
	 */
	public record Entry(String id, String tab, int price, String rarity, String source, int color, int color2, ParticleOptions particle) {
		public ParticleOptions fx() {
			return particle != null ? particle : new DustParticleOptions(color, 1.0F);
		}

		public boolean fromBoss() {
			return source.startsWith("boss:");
		}
	}

	public static final List<Entry> ALL = new ArrayList<>();

	static {
		// 탈것 (11)
		e("dire_wolf", "mount", 1200, "epic", "shop");
		e("flame_horse", "mount", 0, "epic", "boss:basalt_scorpion");
		e("frost_deer", "mount", 0, "epic", "boss:frost_lich");
		e("storm_griffon", "mount", 0, "legendary", "boss:tempest_colossus");
		e("void_wyvern", "mount", 0, "legendary", "boss:end_rift_knight");
		e("golem_chariot", "mount", 2000, "epic", "shop");
		e("cloud_sheep", "mount", 600, "rare", "shop");
		e("king_snail", "mount", 400, "rare", "shop");
		e("chubby_frog", "mount", 0, "rare", "boss:cauldron_witch");
		e("bee_bear", "mount", 800, "rare", "shop");
		e("penguin_sled", "mount", 900, "epic", "season");
		// 펫 (9)
		e("shadow_crow", "pet", 500, "rare", "shop");
		e("fire_fox", "pet", 700, "epic", "shop");
		e("brass_drone", "pet", 0, "epic", "boss:lantern_wraith");
		e("baby_wyvern", "pet", 0, "legendary", "boss:nebula_eclipse_twins");
		e("fluffy_bunny", "pet", 300, "rare", "shop");
		e("spore_buddy", "pet", 250, "common", "shop");
		e("baby_whale", "pet", 0, "epic", "boss:prismarine_kraken");
		e("star_jellyfish", "pet", 1000, "epic", "shop");
		e("chatty_parrot", "pet", 400, "rare", "shop");
		// 머리
		c("ash_crown", "head", 800, "legendary", "shop", 0xF5C542, ParticleTypes.SMALL_FLAME);
		c("deepslate_horns", "head", 450, "epic", "shop", 0x4A4A55, null);
		c("sculk_eclipse", "head", 1200, "legendary", "shop", 0x2BD9C9, ParticleTypes.SCULK_SOUL);
		c("cat_ears", "head", 200, "rare", "shop", 0xF2D7B6, null);
		c("flower_crown", "head", 250, "rare", "shop", 0xFFD93D, ParticleTypes.CHERRY_LEAVES);
		c("frog_hood", "head", 300, "rare", "shop", 0x8BD450, null);
		// 얼굴
		c("sculk_eyepatch", "face", 120, "common", "shop", 0x1E2A3A, null);
		c("wolf_mask", "face", 300, "rare", "shop", 0xB3261E, null);
		c("ender_eyes", "face", 450, "epic", "shop", 0xB57BFF, ParticleTypes.PORTAL);
		c("peach_blush", "face", 50, "common", "shop", 0xFFB3A7, null);
		c("star_monocle", "face", 180, "rare", "shop", 0xFFE680, ParticleTypes.WAX_ON);
		c("brass_glasses", "face", 90, "common", "shop", 0xB08D57, null);
		// 등
		c("lava_wings", "back", 1500, "legendary", "limited", 0xFF6A1A, ParticleTypes.SMALL_FLAME);
		c("twin_blades", "back", 700, "epic", "shop", 0x2B2B33, ParticleTypes.CRIT);
		c("storm_cape", "back", 600, "epic", "shop", 0x1F2A5A, ParticleTypes.ELECTRIC_SPARK);
		c("glass_butterfly", "back", 900, "epic", "shop", 0xFFC8E8, ParticleTypes.CHERRY_LEAVES);
		c("dawn_wings", "back", 1200, "legendary", "shop", 0xBCE7FD, ParticleTypes.END_ROD);
		c("bear_backpack", "back", 300, "rare", "shop", 0xC8873A, ParticleTypes.FALLING_HONEY);
		// 허리·꼬리
		c("rusty_chains", "waist", 150, "common", "shop", 0x8A5A3A, null);
		c("soul_lantern", "waist", 350, "rare", "shop", 0x6FE3E0, ParticleTypes.SOUL_FIRE_FLAME);
		c("quiver_belt", "waist", 200, "rare", "shop", 0x8B5A2B, null);
		c("fox_tail", "waist", 400, "rare", "shop", 0xFF8A3D, null);
		c("cat_tail", "waist", 350, "rare", "shop", 0x1A1A1A, null);
		c("pixel_balloon", "waist", 100, "common", "shop", 0xFF6B9A, null);
		// 오라
		c("storm_spark", "aura", 1800, "legendary", "shop", 0xB8F2FF, ParticleTypes.ELECTRIC_SPARK);
		c("void_flame", "aura", 1500, "legendary", "shop", 0x7A3FC8, ParticleTypes.REVERSE_PORTAL);
		c("hunter_constellation", "aura", 0, "legendary", "all_bosses", 0xFFD34D, ParticleTypes.WAX_ON);
		c("spring_petals", "aura", 800, "epic", "limited", 0xFFB7D5, ParticleTypes.CHERRY_LEAVES);
		c("firefly_swarm", "aura", 600, "epic", "shop", 0xF5E663, ParticleTypes.FIREFLY);
		c("rainbow_bubbles", "aura", 500, "rare", "shop", 0xA0E9FF, ParticleTypes.BUBBLE_POP);
		// 발자국
		c("ember_steps", "foot", 500, "epic", "shop", 0xFF5E3A, ParticleTypes.SMALL_FLAME);
		c("deepslate_cracks", "foot", 400, "rare", "shop", 0x6B6B73, ParticleTypes.DUST_PLUME);
		c("sculk_mist", "foot", 350, "rare", "shop", 0x1F4E5A, ParticleTypes.SCULK_SOUL);
		c("jelly_paws", "foot", 250, "rare", "shop", 0xFFA6C9, ParticleTypes.HEART);
		c("note_steps", "foot", 250, "rare", "shop", 0x7FD1FF, ParticleTypes.NOTE);
		c("rainbow_trail", "foot", 700, "epic", "shop", 0xFFD1DC, ParticleTypes.CLOUD);
		// 무기 스킨 (때릴 때 연출)
		c("magma_greatsword", "weapon", 1200, "legendary", "shop", 0xFF5E1A, ParticleTypes.LAVA);
		c("frost_longbow", "weapon", 1000, "epic", "shop", 0xB8F2FF, ParticleTypes.SNOWFLAKE);
		c("void_scythe", "weapon", 1500, "legendary", "limited", 0x9B4DFF, ParticleTypes.REVERSE_PORTAL);
		c("strawberry_sword", "weapon", 500, "rare", "shop", 0xFF4D6D, ParticleTypes.HEART);
		c("vine_bow", "weapon", 450, "rare", "shop", 0x6BBF59, ParticleTypes.CHERRY_LEAVES);
		c("carrot_trident", "weapon", 300, "rare", "shop", 0xFF9A1F, ParticleTypes.HAPPY_VILLAGER);
		// 칭호 색 (이름 앞 [Lv.N] 그라데이션)
		t("gold_gradient", 500, "epic", 0xF5C542, 0xB87333);
		t("nether_ember", 400, "rare", 0xFF5E3A, 0x8B1E1E);
		t("glacier", 400, "rare", 0xB8F2FF, 0x3A86FF);
		t("lavender", 300, "rare", 0xE0BBE4, 0x957DAD);
		t("peach_cloud", 200, "common", 0xFFD1DC, 0xBCE7FD);
		t("moss_sprout", 150, "common", 0xA8E6CF, 0x56AB2F);
		// 보스 12종 모두 처치 보상 칭호 (상점 판매 안 함)
		ALL.add(new Entry("boss_hunter", "title", 0, "legendary", "all_bosses", 0xFFD34D, 0xB31B1B, null));
	}

	private Collectibles() {
	}

	private static void e(String id, String tab, int price, String rarity, String source) {
		ALL.add(new Entry(id, tab, price, rarity, source, 0, 0, null));
	}

	private static void c(String id, String tab, int price, String rarity, String source, int color, ParticleOptions p) {
		ALL.add(new Entry(id, tab, price, rarity, source, color, 0, p));
	}

	private static void t(String id, int price, String rarity, int from, int to) {
		ALL.add(new Entry(id, "title", price, rarity, "shop", from, to, null));
	}

	public static Optional<Entry> find(String id) {
		return ALL.stream().filter(x -> x.id().equals(id)).findFirst();
	}

	/** 이 보스를 처음 잡으면 열리는 탈것·펫. */
	public static List<Entry> fromBoss(String bossId) {
		return ALL.stream().filter(x -> x.source().equals("boss:" + bossId)).toList();
	}
}
