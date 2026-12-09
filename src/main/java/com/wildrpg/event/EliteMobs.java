package com.wildrpg.event;

import com.wildrpg.WildRpgMod;
import com.wildrpg.boss.WildBoss;
import com.wildrpg.registry.ModItems;
import java.util.List;
import java.util.Locale;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;

/**
 * 정예 몹 (기획서 6·10절). 자연 스폰 적대 몹의 2%: 금색 "★ 정예" 이름, 체력 3배, 공격 1.5배, 특성 하나.
 * 상태는 엔티티 태그로 저장되므로 재접속해도 유지됩니다.
 */
public final class EliteMobs {
	public static final String TAG = "wildrpg_elite";
	private static final String TRAIT_PREFIX = "wildrpg_elite_";
	public static final double CHANCE = 0.02;
	public static final int COIN_MULTIPLIER = 5;
	public static final double STONE_CHANCE = 0.10;

	public enum Trait {
		FIRE(ParticleTypes.FLAME, ChatFormatting.RED),
		FROST(ParticleTypes.SNOWFLAKE, ChatFormatting.AQUA),
		THORNS(ParticleTypes.CRIT, ChatFormatting.GREEN),
		VAMPIRE(ParticleTypes.DAMAGE_INDICATOR, ChatFormatting.DARK_RED),
		SWIFT(ParticleTypes.CLOUD, ChatFormatting.WHITE);

		final ParticleOptions particle;
		final ChatFormatting color;

		Trait(ParticleOptions particle, ChatFormatting color) {
			this.particle = particle;
			this.color = color;
		}

		public String id() {
			return name().toLowerCase(Locale.ROOT);
		}

		public static Trait byId(String id) {
			for (Trait t : values()) {
				if (t.id().equals(id)) {
					return t;
				}
			}
			return null;
		}
	}

	private EliteMobs() {
	}

	public static void onNaturalSpawn(Mob mob) {
		if (mob instanceof Enemy && !(mob instanceof WildBoss) && mob.getRandom().nextDouble() < CHANCE) {
			Trait[] all = Trait.values();
			makeElite(mob, all[mob.getRandom().nextInt(all.length)]);
		}
	}

	public static void makeElite(Mob mob, Trait trait) {
		mob.addTag(TAG);
		mob.addTag(TRAIT_PREFIX + trait.id());
		mob.setCustomName(Component.translatable("entity.wildrpg.elite", mob.getType().getDescription())
				.withStyle(ChatFormatting.GOLD)
				.append(Component.literal(" ").append(Component.translatable("elite.wildrpg." + trait.id())).withStyle(trait.color)));
		mob.setCustomNameVisible(true);
		boost(mob.getAttribute(Attributes.MAX_HEALTH), "elite/health", 2.0);
		boost(mob.getAttribute(Attributes.ATTACK_DAMAGE), "elite/attack", 0.5);
		if (trait == Trait.SWIFT) {
			boost(mob.getAttribute(Attributes.MOVEMENT_SPEED), "elite/speed", 0.3);
		}
		// 외형(머리 위 왕관 + 발밑 고리)은 클라이언트가 이름표의 특성 키를 보고 그림: EliteLook
		mob.setHealth(mob.getMaxHealth());
	}

	private static void boost(AttributeInstance attr, String id, double extra) {
		if (attr != null) {
			attr.addOrReplacePermanentModifier(new AttributeModifier(WildRpgMod.id(id), extra, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
		}
	}

	public static boolean isElite(Entity entity) {
		return entity.entityTags().contains(TAG);
	}

	public static Trait trait(Entity entity) {
		for (String tag : entity.entityTags()) {
			if (tag.startsWith(TRAIT_PREFIX)) {
				Trait t = Trait.byId(tag.substring(TRAIT_PREFIX.length()));
				if (t != null) {
					return t;
				}
			}
		}
		return null;
	}

	/** 피해가 들어간 뒤: 정예가 때렸으면 특성 효과, 가시 정예가 맞았으면 반사. */
	static void afterDamage(LivingEntity victim, DamageSource source, float taken) {
		if (taken <= 0) {
			return;
		}
		if (source.getEntity() instanceof Mob attacker && isElite(attacker) && source.getDirectEntity() == attacker) {
			Trait t = trait(attacker);
			if (t == Trait.FIRE) {
				victim.igniteForSeconds(4);
			} else if (t == Trait.FROST) {
				victim.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1));
			} else if (t == Trait.VAMPIRE) {
				attacker.heal(taken * 0.5F);
			}
		}
		if (isElite(victim) && trait(victim) == Trait.THORNS && source.getDirectEntity() instanceof LivingEntity hitter
				&& hitter != victim && victim.level() instanceof ServerLevel level) {
			hitter.hurtServer(level, level.damageSources().thorns(victim), taken * 0.2F);
		}
	}

	/** 처치 보상: 10% 확률 강화석 (코인 5배는 WildRpgEvents 에서). */
	static void onKilled(LivingEntity entity, ServerPlayer killer) {
		if (killer.getRandom().nextDouble() < STONE_CHANCE && entity.level() instanceof ServerLevel level) {
			level.addFreshEntity(new ItemEntity(level, entity.getX(), entity.getY() + 0.5, entity.getZ(), new ItemStack(ModItems.ENHANCEMENT_STONE)));
		}
	}

	/** 플레이어 주변 정예 몹에 특성 파티클 (10틱마다). */
	static void tick(MinecraftServer server) {
		for (ServerPlayer player : server.getPlayerList().getPlayers()) {
			ServerLevel level = player.level();
			List<Mob> elites = level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(32), EliteMobs::isElite);
			for (Mob mob : elites) {
				Trait t = trait(mob);
				level.sendParticles(t == null ? ParticleTypes.ENCHANT : t.particle, mob.getX(), mob.getY() + mob.getBbHeight() * 0.6, mob.getZ(),
						3, mob.getBbWidth() * 0.5, mob.getBbHeight() * 0.35, mob.getBbWidth() * 0.5, 0.01);
			}
		}
	}
}
