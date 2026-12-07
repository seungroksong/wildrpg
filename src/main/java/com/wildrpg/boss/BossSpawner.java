package com.wildrpg.boss;

import com.wildrpg.WildRpgMod;
import com.wildrpg.economy.RpgState;
import com.wildrpg.lobby.LobbyManager;
import com.wildrpg.registry.ModItems;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** 보스 소환: 소환석(메인 4종), 조건부 자연 출현(추가 8종), 관리자 명령. */
public final class BossSpawner {
	private static final int NATURAL_COOLDOWN = 20 * 60 * 20;
	private static final Map<UUID, Integer> lastNatural = new HashMap<>();

	private BossSpawner() {
	}

	/** 소환석 → (보스 id, 먼저 잡아야 하는 보스 id 또는 null). */
	public static String[] stoneBoss(Item item) {
		if (item == ModItems.MOSS_SUMMON_STONE) {
			return new String[] {"moss_colossus", null};
		}
		if (item == ModItems.FROST_SUMMON_STONE) {
			return new String[] {"frost_lich", "moss_colossus"};
		}
		if (item == ModItems.LAVA_SUMMON_STONE) {
			return new String[] {"basalt_scorpion", "frost_lich"};
		}
		if (item == ModItems.VOID_SUMMON_STONE) {
			return new String[] {"end_rift_knight", "basalt_scorpion"};
		}
		return null;
	}

	/** 소환석 사용. 성공하면 true (호출한 쪽이 돌을 하나 줄임). */
	public static boolean useStone(ServerPlayer player, String[] boss) {
		ServerLevel level = (ServerLevel) player.level();
		if (level.dimension() == LobbyManager.LOBBY) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.boss.no_lobby").withStyle(ChatFormatting.RED));
			return false;
		}
		if (boss[1] != null && !player.isCreative() && !RpgState.isBossDefeated(player, WildRpgMod.id(boss[1]).toString())) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.boss.need_previous",
					Component.translatable("entity.wildrpg." + boss[1])).withStyle(ChatFormatting.RED));
			return false;
		}
		if (bossNear(level, player.position())) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.boss.already").withStyle(ChatFormatting.RED));
			return false;
		}
		Vec3 look = player.getLookAngle();
		Vec3 at = player.position().add(look.x * 8, 0, look.z * 8);
		return spawn(level, boss[0], at) != null;
	}

	public static boolean bossNear(ServerLevel level, Vec3 at) {
		return !level.getEntitiesOfClass(Mob.class, new AABB(at, at).inflate(64), m -> m instanceof WildBoss && m.isAlive()).isEmpty();
	}

	/** 보스 한 마리(쌍둥이는 둘)를 세웁니다. */
	public static Mob spawn(ServerLevel level, String id, Vec3 at) {
		if (id.equals("nebula_eclipse_twins")) {
			Mob a = spawnOne(level, "nebula_eclipse_twins", at.add(-3, 0, 0));
			Mob b = spawnOne(level, "eclipse_twin", at.add(3, 0, 0));
			if (a != null && b != null) {
				BossBrain.link(a, b);
			}
			return a;
		}
		return spawnOne(level, id, at);
	}

	private static Mob spawnOne(ServerLevel level, String id, Vec3 at) {
		EntityType<? extends Mob> type = BossRegistry.TYPES.get(id);
		if (type == null) {
			return null;
		}
		Mob mob = type.create(level, EntitySpawnReason.MOB_SUMMONED);
		if (mob == null) {
			return null;
		}
		double y = BossBrain.groundY(level, at);
		mob.snapTo(at.x, y, at.z, level.getRandom().nextFloat() * 360, 0);
		equip(mob, id);
		level.addFreshEntity(mob);
		level.playSound(null, at.x, y, at.z, SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE, 1.5F, 0.7F);
		level.sendParticles(net.minecraft.core.particles.ParticleTypes.SONIC_BOOM, at.x, y + 1, at.z, 1, 0, 0, 0, 0);
		return mob;
	}

	private static void equip(Mob mob, String id) {
		Item hand = switch (id) {
			case "deepslate_skeleton_lord", "nebula_eclipse_twins" -> Items.BOW;
			case "blood_moon_hunter" -> Items.NETHERITE_AXE;
			case "end_rift_knight", "eclipse_twin" -> Items.NETHERITE_SWORD;
			case "sandstorm_pharaoh" -> Items.GOLDEN_SWORD;
			default -> null;
		};
		if (hand != null) {
			mob.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(hand));
			mob.setDropChance(EquipmentSlot.MAINHAND, 0);
		}
	}

	// ---------- 자연 출현 (1분마다 플레이어당 3%, 20분 대기) ----------

	public static void naturalTick(MinecraftServer server) {
		int now = server.getTickCount();
		for (ServerPlayer p : server.getPlayerList().getPlayers()) {
			if (p.isSpectator() || p.isCreative()) {
				continue;
			}
			Integer last = lastNatural.get(p.getUUID());
			if (last != null && now - last < NATURAL_COOLDOWN) {
				continue;
			}
			ServerLevel level = (ServerLevel) p.level();
			String id = naturalBoss(level, p);
			if (id == null || p.getRandom().nextFloat() >= 0.03F || bossNear(level, p.position())) {
				continue;
			}
			double a = p.getRandom().nextDouble() * Math.PI * 2;
			Vec3 at = p.position().add(Math.cos(a) * 14, 0, Math.sin(a) * 14);
			if (spawn(level, id, at) != null) {
				lastNatural.put(p.getUUID(), now);
				p.sendSystemMessage(Component.translatable("message.wildrpg.boss.appeared",
						Component.translatable("entity.wildrpg." + id)).withStyle(ChatFormatting.DARK_RED));
			}
		}
	}

	/** 지금 이 플레이어 자리에서 나올 수 있는 추가 보스 (기획서 9-3절 소환 조건). */
	private static String naturalBoss(ServerLevel level, ServerPlayer p) {
		BlockPos pos = p.blockPosition();
		Holder<Biome> biome = level.getBiome(pos);
		boolean night = level.isDarkOutside();
		if (level.dimension() == Level.END) {
			return RpgState.isBossDefeated(p, WildRpgMod.id("end_rift_knight").toString()) ? "nebula_eclipse_twins" : null;
		}
		if (level.dimension() != Level.OVERWORLD) {
			return null;
		}
		if (night && level.getMoonBrightness(pos) >= 1.0F) {
			return "blood_moon_hunter";
		}
		if (level.isThundering() && pos.getY() > 100) {
			return "tempest_colossus";
		}
		if (pos.getY() < 0) {
			return "deepslate_skeleton_lord";
		}
		if (pos.getY() < 30 && level.getMaxLocalRawBrightness(pos) < 5) {
			return "lantern_wraith";
		}
		if (p.isInWater() && biome.is(BiomeTags.IS_DEEP_OCEAN)) {
			return "prismarine_kraken";
		}
		if (biome.is(Biomes.DESERT)) {
			return "sandstorm_pharaoh";
		}
		if (night && (biome.is(Biomes.SWAMP) || biome.is(Biomes.MANGROVE_SWAMP))) {
			return "cauldron_witch";
		}
		return null;
	}
}
