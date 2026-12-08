package com.wildrpg.collection;

import com.wildrpg.WildRpgMod;
import com.wildrpg.collection.Collectibles.Entry;
import com.wildrpg.lobby.LobbyManager;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.equine.Horse;
import net.minecraft.world.entity.animal.happyghast.HappyGhast;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.projectile.hurtingprojectile.DragonFireball;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * 탈것 (기획서 11-1). 복셀 모델이 있으면 CompanionEntities 엔티티로, 아직 없으면 바닐라 말(지상)·해피 가스트(비행)로 보임.
 * 소환 → 바로 탑승, 내리고 5초 지나면 사라짐. 특수 능력은 매 틱(패시브)과 R 키(액티브).
 */
public final class MountService {
	public static final String TAG = "wildrpg_companion";
	private static final Identifier SPEED_ID = WildRpgMod.id("mount/ice");
	private static final Map<UUID, Active> ACTIVE = new HashMap<>();

	private record Active(String id, UUID entity) {
	}

	private static final Map<UUID, Integer> idle = new HashMap<>();
	private static final Map<UUID, Integer> skillCooldown = new HashMap<>();

	private MountService() {
	}

	public static String activeId(ServerPlayer p) {
		Active a = ACTIVE.get(p.getUUID());
		return a == null ? null : a.id();
	}

	public static boolean isTracked(Entity e) {
		return ACTIVE.values().stream().anyMatch(a -> a.entity().equals(e.getUUID()));
	}

	static boolean flying(String id) {
		return id.equals("storm_griffon") || id.equals("void_wyvern");
	}

	public static void summon(ServerPlayer p, Entry e) {
		ServerLevel level = (ServerLevel) p.level();
		if (level.dimension() == LobbyManager.LOBBY) {
			p.sendSystemMessage(Component.translatable("message.wildrpg.collect.no_lobby").withStyle(ChatFormatting.RED));
			return;
		}
		dismiss(p);
		boolean voxel = CompanionEntities.MODELLED.contains(e.id());
		Mob mob = flying(e.id()) ? (voxel ? CompanionEntities.FLYING_MOUNT : EntityTypes.HAPPY_GHAST).create(level, EntitySpawnReason.MOB_SUMMONED)
				: (voxel ? CompanionEntities.GROUND_MOUNT : EntityTypes.HORSE).create(level, EntitySpawnReason.MOB_SUMMONED);
		if (mob == null) {
			return;
		}
		if (mob instanceof CompanionEntities.Modelled mm) {
			mm.setModel(e.id());
		}
		mob.snapTo(p.getX(), p.getY(), p.getZ(), p.getYRot(), 0);
		mob.addTag(TAG);
		mob.setPersistenceRequired();
		mob.setPermanentlyInvulnerable(true);
		mob.setCustomName(Component.translatable("message.wildrpg.collect.mount_name", p.getDisplayName(),
				Component.translatable("collect.wildrpg." + e.id())));
		mob.setCustomNameVisible(false);
		if (mob instanceof Horse horse) {
			horse.setTamed(true);
			horse.setOwner(p);
			horse.setItemSlot(EquipmentSlot.SADDLE, new ItemStack(Items.SADDLE));
			ItemStack armor = switch (e.id()) {
				case "dire_wolf" -> new ItemStack(Items.NETHERITE_HORSE_ARMOR);
				case "golem_chariot" -> new ItemStack(Items.IRON_HORSE_ARMOR);
				case "frost_deer" -> new ItemStack(Items.DIAMOND_HORSE_ARMOR);
				default -> ItemStack.EMPTY;
			};
			horse.setItemSlot(EquipmentSlot.BODY, armor);
			base(horse, Attributes.MOVEMENT_SPEED, switch (e.id()) {
				case "dire_wolf" -> 0.36;
				case "frost_deer" -> 0.33;
				case "flame_horse" -> 0.31;
				case "golem_chariot", "penguin_sled" -> 0.27;
				case "bee_bear" -> 0.24;
				case "king_snail" -> 0.18;
				default -> 0.25;
			});
			base(horse, Attributes.JUMP_STRENGTH, e.id().equals("chubby_frog") ? 1.6 : 0.7);
			base(horse, Attributes.MAX_HEALTH, 40);
			base(horse, Attributes.SAFE_FALL_DISTANCE, e.id().equals("cloud_sheep") || e.id().equals("chubby_frog") ? 64 : 6);
			horse.setHealth(40);
		} else if (mob instanceof HappyGhast ghast) {
			DyeColor color = e.id().equals("void_wyvern") ? DyeColor.PURPLE : DyeColor.LIGHT_BLUE;
			ghast.setItemSlot(EquipmentSlot.BODY, new ItemStack(Items.HARNESS.asList().get(color.getId())));
			base(ghast, Attributes.FLYING_SPEED, e.id().equals("storm_griffon") ? 0.09 : 0.07);
		}
		ACTIVE.put(p.getUUID(), new Active(e.id(), mob.getUUID()));
		level.addFreshEntity(mob);
		p.startRiding(mob, true, true);
		level.sendParticles(ParticleTypes.POOF, mob.getX(), mob.getY() + 1, mob.getZ(), 20, 0.6, 0.6, 0.6, 0.02);
		level.playSound(null, mob.blockPosition(), SoundEvents.HORSE_SADDLE.value(), SoundSource.PLAYERS, 1, 1);
	}

	private static void base(LivingEntity mob, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attr, double v) {
		AttributeInstance inst = mob.getAttribute(attr);
		if (inst != null) {
			inst.setBaseValue(v);
		}
	}

	public static void dismiss(ServerPlayer p) {
		Active a = ACTIVE.remove(p.getUUID());
		if (a == null) {
			return;
		}
		Entity e = ((ServerLevel) p.level()).getEntity(a.entity());
		if (e == null) {
			// 다른 차원에 있으면 서버 전체에서 찾기
			for (ServerLevel l : p.level().getServer().getAllLevels()) {
				e = l.getEntity(a.entity());
				if (e != null) {
					break;
				}
			}
		}
		if (e != null) {
			e.ejectPassengers();
			e.discard();
		}
	}

	// ---------- 매 틱 ----------

	public static void tick(MinecraftServer server) {
		Iterator<Map.Entry<UUID, Active>> it = ACTIVE.entrySet().iterator();
		while (it.hasNext()) {
			Map.Entry<UUID, Active> en = it.next();
			ServerPlayer p = server.getPlayerList().getPlayer(en.getKey());
			Entity e = p == null ? null : ((ServerLevel) p.level()).getEntity(en.getValue().entity());
			if (p == null || !(e instanceof Mob mob) || !mob.isAlive()) {
				if (e != null) {
					e.discard();
				}
				it.remove();
				continue;
			}
			// 주인 말고 다른 사람은 못 탐
			Entity rider = mob.getFirstPassenger();
			if (rider != null && rider != p) {
				mob.ejectPassengers();
			}
			if (rider != p) {
				int t = idle.merge(p.getUUID(), 1, Integer::sum);
				if (t > 100) {
					idle.remove(p.getUUID());
					mob.discard();
					it.remove();
				}
				continue;
			}
			idle.remove(p.getUUID());
			passive(p, mob, en.getValue().id());
		}
	}

	private static void passive(ServerPlayer p, Mob mob, String id) {
		ServerLevel level = (ServerLevel) mob.level();
		boolean moving = mob.getDeltaMovement().horizontalDistanceSqr() > 0.01;
		BlockPos below = mob.blockPosition().below();
		switch (id) {
			case "dire_wolf" -> {
				if (moving) {
					Vec3 ahead = mob.position().add(mob.getLookAngle().multiply(1.5, 0, 1.5));
					for (LivingEntity t : level.getEntitiesOfClass(LivingEntity.class, new AABB(ahead, ahead).inflate(1.2), x -> x instanceof Enemy)) {
						Vec3 d = t.position().subtract(mob.position()).normalize();
						t.push(d.x * 1.2, 0.3, d.z * 1.2);
					}
				}
			}
			case "flame_horse" -> {
				effect(p, MobEffects.FIRE_RESISTANCE);
				effect(mob, MobEffects.FIRE_RESISTANCE);
				if (mob.isInLava()) {
					Vec3 v = mob.getDeltaMovement();
					mob.setDeltaMovement(v.x, Math.max(v.y, 0.12), v.z);
				}
				if (moving && mob.tickCount % 2 == 0) {
					level.sendParticles(ParticleTypes.FLAME, mob.getX(), mob.getY() + 0.1, mob.getZ(), 2, 0.3, 0, 0.3, 0.01);
				}
			}
			case "frost_deer" -> freezeWater(level, mob);
			case "storm_griffon" -> {
				if (mob.tickCount % 4 == 0) {
					level.sendParticles(ParticleTypes.ELECTRIC_SPARK, mob.getX(), mob.getY() + 1, mob.getZ(), 3, 1.5, 0.5, 1.5, 0);
				}
			}
			case "void_wyvern" -> {
				if (mob.tickCount % 4 == 0) {
					level.sendParticles(ParticleTypes.REVERSE_PORTAL, mob.getX(), mob.getY() + 1, mob.getZ(), 4, 1.5, 0.5, 1.5, 0);
				}
			}
			case "golem_chariot" -> {
				if (moving) {
					breakWeakBlocks(level, mob);
				}
			}
			case "cloud_sheep" -> {
				if (!mob.onGround() && mob.getDeltaMovement().y < 0) {
					effect(mob, MobEffects.SLOW_FALLING);
					level.sendParticles(ParticleTypes.CLOUD, mob.getX(), mob.getY(), mob.getZ(), 1, 0.4, 0, 0.4, 0);
				}
			}
			case "king_snail" -> {
				if (mob.horizontalCollision) {
					Vec3 v = mob.getDeltaMovement();
					mob.setDeltaMovement(v.x, 0.22, v.z);
					mob.resetFallDistance();
				}
			}
			case "bee_bear" -> {
				BlockState at = level.getBlockState(mob.blockPosition());
				if (at.is(BlockTags.FLOWERS) && mob.tickCount % 40 == 0 && p.getHealth() < p.getMaxHealth()) {
					p.heal(1);
					level.sendParticles(ParticleTypes.HEART, p.getX(), p.getY() + 2, p.getZ(), 2, 0.3, 0.2, 0.3, 0);
				}
			}
			case "penguin_sled" -> {
				AttributeInstance speed = mob.getAttribute(Attributes.MOVEMENT_SPEED);
				boolean ice = level.getBlockState(below).is(BlockTags.ICE) || level.getBlockState(below).is(Blocks.SNOW_BLOCK);
				if (speed != null) {
					if (ice) {
						speed.addOrUpdateTransientModifier(new AttributeModifier(SPEED_ID, 1.2, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
						if (moving) {
							level.sendParticles(ParticleTypes.SNOWFLAKE, mob.getX(), mob.getY() + 0.2, mob.getZ(), 2, 0.4, 0.1, 0.4, 0.02);
						}
					} else {
						speed.removeModifier(SPEED_ID);
					}
				}
			}
			default -> {
			}
		}
	}

	private static void effect(LivingEntity e, net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> eff) {
		e.addEffect(new MobEffectInstance(eff, 40, 0, true, false));
	}

	/** 서리 걸음처럼 발밑 반경 3칸의 물 표면을 녹는 얼음으로. */
	private static void freezeWater(ServerLevel level, Mob mob) {
		BlockPos c = mob.blockPosition().below();
		for (BlockPos pos : BlockPos.betweenClosed(c.offset(-3, 0, -3), c.offset(3, 0, 3))) {
			if (pos.distSqr(c) > 9) {
				continue;
			}
			if (level.getBlockState(pos).is(Blocks.WATER) && level.getFluidState(pos).isSource() && level.getBlockState(pos.above()).isAir()) {
				level.setBlockAndUpdate(pos, Blocks.FROSTED_ICE.defaultBlockState());
				level.scheduleTick(pos, Blocks.FROSTED_ICE, 60 + mob.getRandom().nextInt(60));
			}
		}
	}

	/** 앞을 막는 약한 블록(나뭇잎·풀·꽃 등 단단함 0.5 이하) 부수기. */
	private static void breakWeakBlocks(ServerLevel level, Mob mob) {
		Vec3 look = mob.getLookAngle();
		BlockPos front = BlockPos.containing(mob.getX() + look.x * 1.6, mob.getY(), mob.getZ() + look.z * 1.6);
		for (int dy = 0; dy < 3; dy++) {
			BlockPos pos = front.above(dy);
			BlockState s = level.getBlockState(pos);
			float hardness = s.getDestroySpeed(level, pos);
			if (!s.isAir() && hardness >= 0 && hardness <= 0.5F && !s.hasBlockEntity()) {
				level.destroyBlock(pos, true, mob, 512);
			}
		}
	}

	// ---------- R 키: 탈것 기술 ----------

	public static void skill(ServerPlayer p) {
		Active a = ACTIVE.get(p.getUUID());
		if (a == null || !(p.getVehicle() instanceof Mob mob) || !mob.getUUID().equals(a.entity())) {
			return;
		}
		int now = p.level().getServer().getTickCount();
		Integer ready = skillCooldown.get(p.getUUID());
		if (ready != null && now < ready) {
			p.sendOverlayMessage(Component.translatable("message.wildrpg.collect.cooldown", (ready - now + 19) / 20).withStyle(ChatFormatting.GRAY));
			return;
		}
		ServerLevel level = (ServerLevel) p.level();
		Vec3 look = p.getLookAngle();
		int cd = 60;
		switch (a.id()) {
			case "void_wyvern" -> {
				DragonFireball ball = new DragonFireball(level, p, look.scale(1.5));
				ball.setPos(mob.getX() + look.x * 3, mob.getY() + 1.5 + look.y * 3, mob.getZ() + look.z * 3);
				level.addFreshEntity(ball);
				level.playSound(null, mob.blockPosition(), SoundEvents.ENDER_DRAGON_SHOOT, SoundSource.PLAYERS, 1, 1);
				cd = 80;
			}
			case "storm_griffon" -> {
				mob.setDeltaMovement(look.scale(2.2));
				p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(mob));
				level.sendParticles(ParticleTypes.ELECTRIC_SPARK, mob.getX(), mob.getY() + 1, mob.getZ(), 30, 1, 1, 1, 0.2);
				level.playSound(null, mob.blockPosition(), SoundEvents.TRIDENT_THUNDER.value(), SoundSource.PLAYERS, 0.6F, 1.4F);
			}
			case "dire_wolf" -> {
				for (LivingEntity t : level.getEntitiesOfClass(LivingEntity.class, mob.getBoundingBox().inflate(6), x -> x instanceof Enemy)) {
					Vec3 d = t.position().subtract(mob.position()).normalize();
					t.push(d.x * 2, 0.5, d.z * 2);
					t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1));
				}
				level.playSound(null, mob.blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.PLAYERS, 1, 0.7F);
				level.sendParticles(ParticleTypes.SONIC_BOOM, mob.getX(), mob.getY() + 1, mob.getZ(), 1, 0, 0, 0, 0);
				cd = 160;
			}
			default -> {
				return;
			}
		}
		skillCooldown.put(p.getUUID(), now + cd);
	}
}
