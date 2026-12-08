package com.wildrpg.collection;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.level.block.BonemealSource;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * 펫 (기획서 11-2). 바닐라 몹을 AI 없이 띄워 주인 옆을 따라다니게 하고, 능력은 여기서 직접 처리.
 * 복셀 모델이 있는 펫은 CompanionEntities.PET 으로, 나머지는 아직 바닐라 몹으로 보임.
 */
public final class PetService {
	private static final Map<UUID, UUID> ACTIVE = new HashMap<>();

	private PetService() {
	}

	public static boolean isTracked(Entity e) {
		return ACTIVE.containsValue(e.getUUID());
	}

	private static EntityType<? extends Mob> typeOf(String id) {
		return switch (id) {
			case "shadow_crow", "chatty_parrot" -> EntityTypes.PARROT;
			case "fire_fox" -> EntityTypes.FOX;
			case "brass_drone" -> EntityTypes.ALLAY;
			case "baby_wyvern" -> EntityTypes.VEX;
			case "fluffy_bunny" -> EntityTypes.RABBIT;
			case "spore_buddy" -> EntityTypes.MOOSHROOM;
			case "baby_whale" -> EntityTypes.DOLPHIN;
			default -> EntityTypes.GLOW_SQUID;
		};
	}

	private static boolean walks(String id) {
		return id.equals("fire_fox") || id.equals("fluffy_bunny") || id.equals("spore_buddy");
	}

	/** 장착된 펫을 (다시) 부름. */
	public static void summon(ServerPlayer p) {
		dismiss(p);
		String id = CollectionService.get(p).equipped("pet");
		if (id == null) {
			return;
		}
		ServerLevel level = (ServerLevel) p.level();
		Mob pet = (CompanionEntities.MODELLED.contains(id) ? CompanionEntities.PET : typeOf(id)).create(level, EntitySpawnReason.MOB_SUMMONED);
		if (pet == null) {
			return;
		}
		if (pet instanceof CompanionEntities.Modelled mm) {
			mm.setModel(id);
		}
		pet.snapTo(p.getX() + 1, p.getY() + (walks(id) ? 0 : 1.5), p.getZ() + 1, p.getYRot(), 0);
		pet.addTag(MountService.TAG);
		pet.setNoAi(true);
		pet.setSilent(true);
		pet.setPermanentlyInvulnerable(true);
		pet.setPersistenceRequired();
		pet.setNoGravity(!walks(id));
		if (id.equals("spore_buddy") || id.equals("baby_whale") || id.equals("star_jellyfish")) {
			pet.setBaby(true);
		}
		pet.setCustomName(Component.translatable("collect.wildrpg." + id).withStyle(ChatFormatting.AQUA));
		pet.setCustomNameVisible(true);
		ACTIVE.put(p.getUUID(), pet.getUUID());
		level.addFreshEntity(pet);
		level.sendParticles(ParticleTypes.HEART, pet.getX(), pet.getY() + 0.5, pet.getZ(), 5, 0.3, 0.3, 0.3, 0);
	}

	public static void dismiss(ServerPlayer p) {
		UUID id = ACTIVE.remove(p.getUUID());
		if (id == null) {
			return;
		}
		for (ServerLevel l : p.level().getServer().getAllLevels()) {
			Entity e = l.getEntity(id);
			if (e != null) {
				e.discard();
				return;
			}
		}
	}

	public static void tick(MinecraftServer server) {
		for (ServerPlayer p : server.getPlayerList().getPlayers()) {
			UUID petId = ACTIVE.get(p.getUUID());
			String id = CollectionService.get(p).equipped("pet");
			if (petId == null || id == null) {
				continue;
			}
			ServerLevel level = (ServerLevel) p.level();
			if (!(level.getEntity(petId) instanceof Mob pet) || !pet.isAlive()) {
				// 차원을 옮겼거나 사라졌으면 다시 부름
				summon(p);
				continue;
			}
			follow(p, pet, id);
			ability(p, pet, id, level, server.getTickCount());
		}
	}

	private static void follow(ServerPlayer p, Mob pet, String id) {
		boolean walk = walks(id);
		double side = 1.2;
		float yaw = p.getYRot() * Mth.DEG_TO_RAD;
		Vec3 target = p.position().add(-Mth.sin(yaw) * -0.8 + Mth.cos(yaw) * side, walk ? 0 : 1.8, Mth.cos(yaw) * -0.8 + Mth.sin(yaw) * side);
		if (!walk) {
			target = target.add(0, Math.sin(pet.tickCount * 0.1) * 0.15, 0);
		}
		Vec3 now = pet.position();
		double dist = now.distanceTo(target);
		if (dist > 24) {
			pet.snapTo(target.x, target.y, target.z, p.getYRot(), 0);
			return;
		}
		if (dist < 0.3) {
			return;
		}
		Vec3 step = target.subtract(now).scale(Math.min(1, 0.35 / dist * Math.max(1, dist / 2)));
		Vec3 next = now.add(step);
		if (walk) {
			// 땅을 따라 걷기: 앞칸이 막혔으면 한 칸 오르고, 비었으면 내려감
			BlockPos at = BlockPos.containing(next);
			ServerLevel level = (ServerLevel) pet.level();
			double y = next.y;
			if (!level.getBlockState(at).getCollisionShape(level, at).isEmpty()) {
				y = at.getY() + 1;
			} else if (level.getBlockState(at.below()).getCollisionShape(level, at.below()).isEmpty()) {
				y = Math.max(p.getY(), y - 0.4);
			}
			next = new Vec3(next.x, y, next.z);
		}
		float face = (float) (Mth.atan2(step.z, step.x) * Mth.RAD_TO_DEG) - 90F;
		pet.snapTo(next.x, next.y, next.z, face, 0);
		pet.setYHeadRot(face);
		pet.setYBodyRot(face);
	}

	private static LivingEntity ownerTarget(ServerPlayer p) {
		LivingEntity t = p.getLastHurtMob();
		if (t != null && t.isAlive() && p.tickCount - p.getLastHurtMobTimestamp() < 100 && t.distanceTo(p) < 16) {
			return t;
		}
		return null;
	}

	private static void ability(ServerPlayer p, Mob pet, String id, ServerLevel level, int tick) {
		switch (id) {
			case "shadow_crow" -> {
				LivingEntity t = ownerTarget(p);
				if (t != null && tick % 120 == 0) {
					t.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 80));
					t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 80, 1));
					level.sendParticles(ParticleTypes.SQUID_INK, t.getX(), t.getEyeY(), t.getZ(), 15, 0.3, 0.3, 0.3, 0.02);
				}
			}
			case "fire_fox" -> {
				LivingEntity t = ownerTarget(p);
				if (t != null && tick % 80 == 0) {
					t.igniteForSeconds(4);
					t.hurtServer(level, level.damageSources().mobAttack(pet), 3);
					level.sendParticles(ParticleTypes.FLAME, t.getX(), t.getY() + 1, t.getZ(), 15, 0.3, 0.5, 0.3, 0.02);
				}
				if (level.getMaxLocalRawBrightness(p.blockPosition()) < 6 && tick % 100 == 0) {
					p.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 260, 0, true, false));
				}
			}
			case "brass_drone" -> {
				LivingEntity t = ownerTarget(p);
				if (t != null && tick % 60 == 0) {
					t.hurtServer(level, level.damageSources().mobAttack(pet), 3);
					beam(level, pet.position(), t.position().add(0, 1, 0));
				}
				if (tick % 100 == 0) {
					BlockPos c = p.blockPosition();
					for (BlockPos pos : BlockPos.betweenClosed(c.offset(-8, -6, -8), c.offset(8, 6, 8))) {
						if (level.getBlockState(pos).is(net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.BLOCK,
								net.minecraft.resources.Identifier.fromNamespaceAndPath("c", "ores")))) {
							level.sendParticles(p, ParticleTypes.WAX_ON, true, false, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 3, 0.3, 0.3, 0.3, 0);
						}
					}
				}
			}
			case "baby_wyvern" -> {
				LivingEntity t = ownerTarget(p);
				if (t != null && tick % 80 == 0) {
					t.hurtServer(level, level.damageSources().mobAttack(pet), 4);
					t.igniteForSeconds(2);
					beam(level, pet.position(), t.position().add(0, 1, 0));
					level.playSound(null, pet.blockPosition(), SoundEvents.BLAZE_SHOOT, SoundSource.PLAYERS, 0.5F, 1.6F);
				}
			}
			case "fluffy_bunny" -> {
				if (tick % 200 == 0) {
					BlockPos c = p.blockPosition();
					for (BlockPos pos : BlockPos.betweenClosed(c.offset(-4, -1, -4), c.offset(4, 1, 4))) {
						BlockState s = level.getBlockState(pos);
						if (s.is(BlockTags.CROPS) && s.getBlock() instanceof BonemealableBlock b
								&& b.isValidBonemealTarget(level, pos, s, BonemealSource.MOB) && p.getRandom().nextInt(3) == 0) {
							b.performBonemeal(level, p.getRandom(), pos.immutable(), s, BonemealSource.MOB);
							level.sendParticles(ParticleTypes.HAPPY_VILLAGER, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 4, 0.3, 0.3, 0.3, 0);
						}
					}
				}
			}
			case "spore_buddy" -> {
				if (tick % 400 == 0 && p.getHealth() < p.getMaxHealth()) {
					p.heal(4);
					level.sendParticles(ParticleTypes.SPORE_BLOSSOM_AIR, pet.getX(), pet.getY() + 1, pet.getZ(), 20, 0.5, 0.5, 0.5, 0);
				}
			}
			case "baby_whale" -> {
				if (p.isUnderWater() && tick % 100 == 0) {
					p.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 200, 0, true, false));
					level.sendParticles(ParticleTypes.BUBBLE, pet.getX(), pet.getY() + 0.5, pet.getZ(), 10, 0.3, 0.3, 0.3, 0.1);
				}
			}
			case "star_jellyfish" -> {
				if (tick % 100 == 0 && p.getHealth() < p.getMaxHealth()) {
					p.heal(1);
					beam(level, pet.position(), p.position().add(0, 1, 0));
				}
			}
			case "chatty_parrot" -> {
				if (tick % 100 == 0) {
					LivingEntity near = level.getNearestEntity(LivingEntity.class,
							net.minecraft.world.entity.ai.targeting.TargetingConditions.forNonCombat().selector((e, l) -> e instanceof Enemy),
							p, p.getX(), p.getY(), p.getZ(), p.getBoundingBox().inflate(16));
					if (near != null) {
						p.sendOverlayMessage(Component.translatable("message.wildrpg.collect.parrot_warn", near.getDisplayName(),
								(int) near.distanceTo(p)).withStyle(ChatFormatting.RED));
						level.playSound(null, pet.blockPosition(), SoundEvents.PARROT_IMITATE_ZOMBIE, SoundSource.PLAYERS, 0.8F, 1.2F);
						level.sendParticles(ParticleTypes.ANGRY_VILLAGER, pet.getX(), pet.getY() + 0.8, pet.getZ(), 1, 0, 0, 0, 0);
					}
				}
			}
			default -> {
			}
		}
	}

	private static void beam(ServerLevel level, Vec3 from, Vec3 to) {
		Vec3 d = to.subtract(from);
		int n = (int) (d.length() * 3);
		for (int i = 0; i < n; i++) {
			Vec3 at = from.add(d.scale((double) i / n));
			level.sendParticles(ParticleTypes.END_ROD, at.x, at.y, at.z, 1, 0, 0, 0, 0);
		}
	}
}
