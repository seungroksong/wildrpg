package com.wildrpg.boss;

import com.wildrpg.boss.BossDef.GimmickKind;
import com.wildrpg.boss.BossDef.Kind;
import com.wildrpg.boss.BossDef.Pat;
import com.wildrpg.boss.BossDef.Theme;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.GoalSelector;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Vex;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * 보스 전투 두뇌 (기획서 9-3절). 바닐라 몹 뼈대 클래스마다 하나씩 들고, 매 틱 tick() 을 부릅니다.
 * 예고(바닥 붉은 먼지) → 판정 → 쿨다운의 반복이고, 페이즈·기믹·즉사기·격노·경기장 규칙을 여기서 처리합니다.
 */
public final class BossBrain {
	public static final String DECOY_TAG = "wildrpg_decoy";
	public static final String ADD_TAG = "wildrpg_boss_add";

	private static final int ARENA = 28;
	private static final int SIGHT = 48;
	private static final DustParticleOptions DANGER = new DustParticleOptions(0xFF2A2A, 1.6F);

	final Mob mob;
	final BossDef def;
	private final ServerBossEvent bar;
	private BlockPos home;
	private int age;
	private int phase = 1;
	private boolean enraged;
	private int cooldown = 60;
	private int invuln;
	private int emptyTicks;
	private int ultTimer;
	private int burrowTicks;
	/** 패턴 순서 (무작위가 아니라 정해진 순서라서 외워서 깰 수 있음). */
	private int rotation;
	private boolean decoy;
	private int decoyLife;
	private final List<Telegraph> pending = new ArrayList<>();
	private final List<Pool> pools = new ArrayList<>();
	private final List<UUID> participants = new ArrayList<>();
	// 기믹
	private final List<PlacedBlock> placed = new ArrayList<>();
	private final List<UUID> adds = new ArrayList<>();
	private int gimmickTimer;
	private int exposedTicks;
	private boolean gimmickStarted;
	// 쌍둥이
	UUID partner;
	private int reviveTimer;
	private Vec3 partnerDownAt;
	private String partnerDownType;
	private boolean rewarded;

	public BossBrain(Mob mob, BossDef def) {
		this.mob = mob;
		this.def = def;
		this.bar = new ServerBossEvent(UUID.randomUUID(), mob.getDisplayName(), def.barColor(),
				def.phase2() > 0 ? BossEvent.BossBarOverlay.NOTCHED_10 : BossEvent.BossBarOverlay.PROGRESS);
		this.bar.setDarkenScreen(def.theme() == Theme.VOID || def.theme() == Theme.SOUL);
		this.ultTimer = def.ultimate() == null ? 0 : def.ultimate().interval();
	}

	// ---------- 바닐라 몹 클래스에서 부르는 것 ----------

	/** 바닐라 목표를 모두 버리고 보스용 최소 목표만 둡니다. */
	public static void goals(Mob mob, GoalSelector goals, GoalSelector targets) {
		goals.addGoal(0, new FloatGoal(mob));
		if (mob instanceof PathfinderMob pm && !(mob instanceof Vex)) {
			goals.addGoal(2, new MeleeAttackGoal(pm, 1.1, true));
		}
		goals.addGoal(8, new LookAtPlayerGoal(mob, Player.class, 24.0F));
		targets.addGoal(1, new NearestAttackableTargetGoal<>(mob, Player.class, true));
	}

	public boolean isDecoy() {
		return decoy;
	}

	void makeDecoy() {
		decoy = true;
		decoyLife = 400;
		mob.addTag(DECOY_TAG);
	}

	/** 받은 피해를 고칩니다. 0 이하면 피해 없음. */
	public float filterDamage(DamageSource source, float amount) {
		if (source.getEntity() instanceof ServerPlayer p && !participants.contains(p.getUUID())) {
			participants.add(p.getUUID());
		}
		if (decoy) {
			if (source.getEntity() instanceof ServerPlayer p) {
				p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 3));
				p.sendSystemMessage(Component.translatable("message.wildrpg.boss.decoy").withStyle(ChatFormatting.AQUA));
			}
			burst(ParticleTypes.SNOWFLAKE, 40);
			sound(SoundEvents.GLASS_BREAK, 1.0F, 0.8F);
			mob.discard();
			return 0;
		}
		if (source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
			return amount;
		}
		if (invuln > 0 || burrowTicks > 0 || shielded()) {
			burst(ParticleTypes.ENCHANTED_HIT, 12);
			sound(SoundEvents.SHIELD_BLOCK.value(), 0.8F, 0.7F);
			if (source.getEntity() instanceof ServerPlayer p && age % 10 == 0) {
				p.sendOverlayMessage(Component.translatable(shieldReasonKey()).withStyle(ChatFormatting.RED));
			}
			return 0;
		}
		if (def.gimmick().kind() == GimmickKind.VENTS && gimmickStarted && !placed.isEmpty()) {
			return amount * 0.25F;
		}
		return amount;
	}

	private boolean shielded() {
		if (!gimmickStarted) {
			return false;
		}
		return switch (def.gimmick().kind()) {
			case SEALS -> !placed.isEmpty();
			case ADDS_SHIELD -> liveAdds() >= (def.id().equals("cauldron_witch") ? 2 : 1);
			case LANTERNS -> exposedTicks <= 0;
			default -> false;
		};
	}

	private String shieldReasonKey() {
		return switch (def.gimmick().kind()) {
			case SEALS -> "message.wildrpg.boss.shield.seals";
			case ADDS_SHIELD -> "message.wildrpg.boss.shield.adds";
			case LANTERNS -> "message.wildrpg.boss.shield.lanterns";
			default -> "message.wildrpg.boss.shield.generic";
		};
	}

	public void onDeath(DamageSource source) {
		// die() 는 클라이언트에서도 (사망 엔티티 이벤트로) 불림: 보상·정리는 서버에서만
		if (decoy || !(mob.level() instanceof ServerLevel)) {
			return;
		}
		if (source.getEntity() instanceof ServerPlayer p && !participants.contains(p.getUUID())) {
			participants.add(p.getUUID());
		}
		ServerLevel level = (ServerLevel) mob.level();
		boolean last = true;
		if (def.gimmick().kind() == GimmickKind.TWINS && partner != null
				&& level.getEntity(partner) instanceof Mob other && other.isAlive() && other instanceof WildBoss wb) {
			wb.brain().partnerDown(mob, participants);
			last = false;
		}
		if (last && !rewarded) {
			rewarded = true;
			BossRewards.grant(level, def.rewardId(), mob.position(), participants);
		}
		cleanup();
	}

	/** 엔티티가 사라질 때(죽음·언로드·디스폰). 블록과 졸개, 보스바를 정리. */
	public void cleanup() {
		bar.removeAllPlayers();
		if (mob.level() instanceof ServerLevel level) {
			clearPlaced(level);
			for (UUID id : adds) {
				Entity e = level.getEntity(id);
				if (e != null) {
					e.discard();
				}
			}
		}
		adds.clear();
	}

	// ---------- 매 틱 ----------

	public void tick(ServerLevel level) {
		age++;
		if (home == null) {
			home = mob.blockPosition();
		}
		if (decoy) {
			if (--decoyLife <= 0) {
				mob.discard();
			}
			ambient(level);
			return;
		}
		if (invuln > 0) {
			invuln--;
		}
		List<ServerPlayer> players = playersNear(level, SIGHT);
		updateBar(level, players);
		if (!arenaRules(level, players)) {
			return;
		}
		checkPhase(level, players);
		if (!enraged && age >= def.enrageTicks()) {
			enraged = true;
			announce(players, Component.translatable("message.wildrpg.boss.enrage_title"), Component.translatable("message.wildrpg.boss.enrage_sub"));
			sound(SoundEvents.RAVAGER_ROAR, 2.0F, 0.6F);
			bar.setColor(BossEvent.BossBarColor.RED);
		}
		target(players);
		moveFlyer();
		tickTelegraphs(level, players);
		tickPools(level, players);
		tickGimmick(level, players);
		tickTwins(level);
		if (burrowTicks > 0) {
			burrowTicks--;
			if (burrowTicks == 0) {
				mob.setInvisible(false);
			}
		}
		if (def.ultimate() != null && phase >= def.ultimate().phase() && --ultTimer <= 0) {
			ultTimer = def.ultimate().interval();
			ultimate(level, players);
		} else if (pending.isEmpty() && --cooldown <= 0 && !players.isEmpty() && invuln == 0) {
			startPattern(level, players);
			int base = Math.max(30, 70 - (phase - 1) * 12);
			cooldown = enraged ? base / 2 : base;
		}
		ambient(level);
	}

	private List<ServerPlayer> playersNear(ServerLevel level, double range) {
		List<ServerPlayer> list = new ArrayList<>();
		for (ServerPlayer p : level.players()) {
			if (p.isAlive() && !p.isSpectator() && !p.isCreative() && p.distanceToSqr(mob) < range * range) {
				list.add(p);
			}
		}
		return list;
	}

	private void updateBar(ServerLevel level, List<ServerPlayer> players) {
		if (age % 10 == 0) {
			for (ServerPlayer p : level.players()) {
				boolean near = p.distanceToSqr(mob) < SIGHT * SIGHT;
				if (near && !bar.getPlayers().contains(p)) {
					bar.addPlayer(p);
				} else if (!near && bar.getPlayers().contains(p)) {
					bar.removePlayer(p);
				}
			}
		}
		bar.setProgress(Mth.clamp(mob.getHealth() / mob.getMaxHealth(), 0, 1));
		Component name = mob.getDisplayName().copy();
		if (phase > 1) {
			name = Component.translatable("message.wildrpg.boss.bar_phase", name, phase);
		}
		if (enraged) {
			name = Component.translatable("message.wildrpg.boss.bar_enraged", name);
		}
		bar.setName(name);
	}

	/** 경기장 규칙. false 면 이번 틱은 더 진행하지 않음. */
	private boolean arenaRules(ServerLevel level, List<ServerPlayer> players) {
		if (players.isEmpty()) {
			if (++emptyTicks > 600) {
				for (ServerPlayer p : level.players()) {
					if (p.distanceToSqr(mob) < 96 * 96) {
						p.sendSystemMessage(Component.translatable("message.wildrpg.boss.left", mob.getDisplayName()).withStyle(ChatFormatting.GRAY));
					}
				}
				killTwinPartner(level);
				mob.discard();
			}
			return false;
		}
		emptyTicks = 0;
		if (mob.blockPosition().distSqr(home) > ARENA * ARENA) {
			mob.teleportTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5);
			mob.heal(mob.getMaxHealth() * 0.10F);
			burst(ParticleTypes.REVERSE_PORTAL, 40);
		}
		return true;
	}

	private void killTwinPartner(ServerLevel level) {
		if (partner != null && level.getEntity(partner) instanceof Mob other) {
			other.discard();
		}
	}

	private void checkPhase(ServerLevel level, List<ServerPlayer> players) {
		float frac = mob.getHealth() / mob.getMaxHealth();
		int next = phase;
		if (phase == 1 && def.phase2() > 0 && frac <= def.phase2()) {
			next = 2;
		}
		if (next == 2 && def.phase3() > 0 && frac <= def.phase3()) {
			next = 3;
		}
		if (next == phase) {
			return;
		}
		phase = next;
		// 새 페이즈는 그 페이즈의 새 패턴부터 시작
		rotation = (int) def.patterns().stream().filter(x -> x.phase() < phase).count();
		invuln = 60;
		pending.clear();
		sound(SoundEvents.RAVAGER_ROAR, 2.0F, 0.8F);
		burst(ParticleTypes.EXPLOSION, 6);
		burst(themeParticle(), 80);
		for (ServerPlayer p : players) {
			if (p.distanceToSqr(mob) < 10 * 10) {
				Vec3 away = p.position().subtract(mob.position()).normalize().scale(1.4);
				push(p, away.x, 0.5, away.z);
			}
		}
		announce(players, Component.translatable("message.wildrpg.boss.phase_title", phase),
				Component.translatable("message.wildrpg.boss.phase." + def.id() + "." + phase));
		if (def.id().equals("end_rift_knight") && phase == 3) {
			mob.heal(mob.getMaxHealth() * 0.05F);
		}
	}

	private void target(List<ServerPlayer> players) {
		LivingEntity current = mob.getTarget();
		if (current instanceof ServerPlayer p && players.contains(p)) {
			return;
		}
		ServerPlayer nearest = null;
		for (ServerPlayer p : players) {
			if (nearest == null || p.distanceToSqr(mob) < nearest.distanceToSqr(mob)) {
				nearest = p;
			}
		}
		mob.setTarget(nearest);
	}

	/** 날아다니는 뼈대(망령)는 길찾기 대신 직접 다가갑니다. */
	private void moveFlyer() {
		if (mob instanceof Vex && mob.getTarget() != null) {
			LivingEntity t = mob.getTarget();
			mob.getMoveControl().setWantedPosition(t.getX(), t.getEyeY() + 0.5, t.getZ(), def.speed() * 2.5);
			if (mob.distanceToSqr(t) < 4.0 && age % 20 == 0) {
				t.hurtServer((ServerLevel) mob.level(), mob.damageSources().mobAttack(mob), def.power() * 0.6F);
			}
		}
	}

	// ---------- 패턴 ----------

	private void startPattern(ServerLevel level, List<ServerPlayer> players) {
		List<Pat> usable = new ArrayList<>();
		for (Pat p : def.patterns()) {
			if (p.phase() <= phase) {
				usable.add(p);
			}
		}
		if (usable.isEmpty()) {
			return;
		}
		// 페이즈 안에서는 목록 순서대로 돌아감 → 다음 패턴을 예측하고 미리 자리 잡는 게 공략
		Pat pat = usable.get(rotation++ % usable.size());
		Component call = Component.translatable("message.wildrpg.boss.pat." + pat.kind().name().toLowerCase(java.util.Locale.ROOT))
				.withStyle(enraged ? ChatFormatting.DARK_RED : ChatFormatting.GOLD);
		for (ServerPlayer p : players) {
			p.sendOverlayMessage(call);
		}
		ServerPlayer target = mob.getTarget() instanceof ServerPlayer t && players.contains(t)
				? t : players.get(mob.getRandom().nextInt(players.size()));
		float dmg = def.power() * (enraged ? 2.0F : 1.0F);
		Vec3 me = mob.position();
		Vec3 dir = flat(target.position().subtract(me));

		switch (pat.kind()) {
			case SLAM -> {
				sound(SoundEvents.WARDEN_SONIC_CHARGE, 1.5F, 1.4F);
				add(Zone.circle(me, pat.size()), 24, dmg * 1.3F, p -> push(p, 0, 0.8, 0));
			}
			case MARKS -> {
				sound(SoundEvents.EVOKER_PREPARE_ATTACK, 1.5F, 1.0F);
				for (ServerPlayer p : players) {
					add(Zone.circle(p.position(), pat.size()), 22, dmg, this::hitEffect);
					for (int i = 1; i < pat.count(); i++) {
						add(Zone.circle(p.position().add(rand(5), 0, rand(5)), pat.size()), 22 + i * 4, dmg, this::hitEffect);
					}
				}
			}
			case POOL -> {
				sound(SoundEvents.SPLASH_POTION_THROW, 1.5F, 0.7F);
				for (ServerPlayer p : players) {
					for (int i = 0; i < pat.count(); i++) {
						Vec3 at = i == 0 ? p.position() : p.position().add(rand(5), 0, rand(5));
						add(Zone.circle(at, pat.size()), 22 + i * 6, dmg, this::hitEffect)
								.after = () -> pools.add(new Pool(at, pat.size(), 120, dmg * 0.25F));
					}
				}
			}
			case LINE -> {
				sound(SoundEvents.WARDEN_SONIC_CHARGE, 1.5F, 1.0F);
				add(Zone.line(me, dir, pat.size(), 1.6), 26, dmg * 1.4F, this::hitEffect)
						.after = () -> lineBurst(level, me, dir, pat.size());
			}
			case CHARGE -> {
				sound(SoundEvents.RAVAGER_ROAR, 1.2F, 1.3F);
				Vec3 end = me.add(dir.scale(pat.size()));
				add(Zone.line(me, dir, pat.size(), 1.6), 26, dmg * 1.4F, p -> push(p, dir.x * 1.2, 0.5, dir.z * 1.2))
						.after = () -> {
							lineBurst(level, me, dir, pat.size());
							mob.teleportTo(end.x, groundY(level, end), end.z);
						};
			}
			case CROSS -> {
				sound(SoundEvents.WARDEN_SONIC_CHARGE, 1.5F, 0.8F);
				for (Vec3 d : new Vec3[]{new Vec3(1, 0, 0), new Vec3(-1, 0, 0), new Vec3(0, 0, 1), new Vec3(0, 0, -1)}) {
					add(Zone.line(me, d, pat.size(), 1.5), 28, dmg * 1.3F, this::hitEffect)
							.after = () -> lineBurst(level, me, d, pat.size());
				}
			}
			case PULL_SLAM -> {
				sound(SoundEvents.EVOKER_PREPARE_SUMMON, 1.5F, 0.6F);
				pullAll(players, 14, 25);
				add(Zone.circle(me, pat.size()), 32, dmg * 1.3F, p -> push(p, 0, 0.8, 0));
			}
			case SPIKE_LINE -> {
				sound(SoundEvents.EVOKER_PREPARE_ATTACK, 1.5F, 1.4F);
				for (int i = 0; i < pat.count(); i++) {
					Vec3 at = me.add(dir.scale(2 + i * pat.size() / pat.count()));
					add(Zone.circle(at, 1.8), 14 + i * 4, dmg, p -> p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1)));
				}
			}
			case BLINK -> {
				Vec3 to = target.position().add(rand(6), 0, rand(6));
				blinkTo(level, to);
				add(Zone.circle(new Vec3(to.x, groundY(level, to), to.z), pat.size()), 16, dmg, this::hitEffect);
			}
			case BLINK_BEHIND -> {
				Vec3 look = flat(target.getLookAngle());
				Vec3 to = target.position().subtract(look.scale(2.2));
				blinkTo(level, to);
				add(Zone.circle(to, pat.size()), 14, dmg * 1.2F, this::hitEffect);
			}
			case VORTEX -> {
				sound(SoundEvents.ELYTRA_FLYING, 1.5F, 0.6F);
				pullAll(players, pat.size(), 40);
				for (ServerPlayer p : players) {
					p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0));
				}
				add(Zone.circle(me, 4), 40, dmg, this::hitEffect);
			}
			case LIGHTNING -> {
				sound(SoundEvents.TRIDENT_THUNDER.value(), 0.6F, 1.6F);
				for (ServerPlayer p : players) {
					for (int i = 0; i < pat.count(); i++) {
						Vec3 at = i == 0 ? p.position() : p.position().add(rand(7), 0, rand(7));
						add(Zone.circle(at, pat.size()), 24 + i * 5, dmg * 1.2F, this::hitEffect)
								.after = () -> lightning(level, at);
					}
				}
			}
			case BURROW -> {
				sound(SoundEvents.RAVAGER_STEP, 2.0F, 0.5F);
				burst(ParticleTypes.LAVA, 30);
				mob.setInvisible(true);
				burrowTicks = 70;
				Telegraph t = add(Zone.circle(target.position(), pat.size()), 60, dmg * 1.6F, p -> push(p, 0, 1.0, 0));
				t.follow = target;
				t.lockAt = 18;
				t.after = () -> {
					mob.teleportTo(t.zone.center.x, groundY(level, t.zone.center), t.zone.center.z);
					mob.setInvisible(false);
					burrowTicks = 0;
					burst(ParticleTypes.LAVA, 40);
				};
			}
			case GRAVITY -> {
				sound(SoundEvents.SHULKER_SHOOT, 2.0F, 0.5F);
				announce(players, Component.empty(), Component.translatable("message.wildrpg.boss.gravity"));
				for (ServerPlayer p : players) {
					p.addEffect(new MobEffectInstance(MobEffects.LEVITATION, 35, 4));
				}
			}
			case HUNT_MARK -> {
				sound(SoundEvents.WITHER_SPAWN, 0.6F, 1.6F);
				for (int i = 0; i < pat.count(); i++) {
					Telegraph t = add(Zone.circle(target.position(), pat.size()), 60 + i * 50, dmg * 1.6F, this::hitEffect);
					t.follow = target;
					t.lockAt = 12;
				}
			}
			case DARKNESS -> {
				sound(SoundEvents.WARDEN_NEARBY_CLOSER, 2.0F, 1.0F);
				for (ServerPlayer p : players) {
					p.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 140, 0));
				}
				for (ServerPlayer p : players) {
					add(Zone.circle(p.position(), 3), 30, dmg, this::hitEffect);
				}
			}
			case GUST -> {
				sound(SoundEvents.BREEZE_SHOOT, 2.0F, 0.6F);
				add(Zone.line(me, dir, pat.size(), 2.5), 24, dmg * 0.7F, p -> push(p, dir.x * 2.5, 0.6, dir.z * 2.5))
						.after = () -> lineBurst(level, me, dir, pat.size());
			}
			case BATS -> {
				sound(SoundEvents.WITCH_CELEBRATE, 1.5F, 0.8F);
				for (int i = 0; i < pat.count(); i++) {
					Entity bat = EntityTypes.BAT.create(level, EntitySpawnReason.MOB_SUMMONED);
					if (bat != null) {
						bat.setPos(mob.getX() + rand(2), mob.getY() + 2, mob.getZ() + rand(2));
						level.addFreshEntity(bat);
						adds.add(bat.getUUID());
					}
				}
				for (ServerPlayer p : players) {
					if (p.distanceToSqr(mob) < 12 * 12) {
						p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 60, 0));
						p.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0));
					}
				}
			}
			case DECOYS -> spawnDecoys(level, pat.count());
			case SUMMON -> summonAdds(level, pat.count());
		}
	}

	/** 맞은 플레이어에게 테마 효과. */
	private void hitEffect(ServerPlayer p) {
		switch (def.theme()) {
			case FROST -> p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1));
			case LAVA -> p.igniteForSeconds(4);
			case SWAMP -> p.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 1));
			case SAND -> p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 80, 9));
			case BLOOD -> p.addEffect(new MobEffectInstance(MobEffects.WITHER, 100, 1));
			case VOID, ECLIPSE -> p.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 100, 0));
			case DEEP -> p.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, 200, 1));
			case SOUL -> p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0));
			default -> {
			}
		}
	}

	private Telegraph add(Zone zone, int windup, float damage, Consumer<ServerPlayer> onHit) {
		// 3페이즈·격노에서는 예고가 짧아짐 (최소 0.6초)
		if (phase >= 3 || enraged) {
			windup = Math.max(12, windup * 4 / 5);
		}
		Telegraph t = new Telegraph(zone, windup, damage, onHit);
		pending.add(t);
		return t;
	}

	private void tickTelegraphs(ServerLevel level, List<ServerPlayer> players) {
		Iterator<Telegraph> it = pending.iterator();
		List<Runnable> afters = new ArrayList<>();
		while (it.hasNext()) {
			Telegraph t = it.next();
			t.ticks--;
			if (t.follow != null && t.ticks > t.lockAt && t.follow.isAlive()) {
				t.zone = t.zone.movedTo(t.follow.position());
			}
			if (t.ticks % 2 == 0) {
				t.zone.draw(level, t.ticks <= t.lockAt ? DANGER : new DustParticleOptions(0xFF8A3A, 1.3F));
			}
			if (t.ticks <= 0) {
				it.remove();
				for (ServerPlayer p : players) {
					if (t.zone.contains(p.position())) {
						p.hurtServer(level, mob.damageSources().mobAttack(mob), t.damage);
						t.onHit.accept(p);
					}
				}
				t.zone.impact(level, themeParticle());
				if (t.after != null) {
					afters.add(t.after);
				}
			}
		}
		if (!afters.isEmpty()) {
			sound(SoundEvents.GENERIC_EXPLODE.value(), 0.7F, 1.3F);
			afters.forEach(Runnable::run);
		}
	}

	private void tickPools(ServerLevel level, List<ServerPlayer> players) {
		Iterator<Pool> it = pools.iterator();
		while (it.hasNext()) {
			Pool pool = it.next();
			pool.ticks--;
			if (pool.ticks % 4 == 0) {
				Zone.circle(pool.at, pool.radius).draw(level, themeParticle());
			}
			if (pool.ticks % 20 == 0) {
				for (ServerPlayer p : players) {
					if (Zone.circle(pool.at, pool.radius).contains(p.position())) {
						p.hurtServer(level, mob.damageSources().magic(), pool.damage);
						if (def.theme() == Theme.LAVA) {
							p.igniteForSeconds(2);
						}
					}
				}
			}
			if (pool.ticks <= 0) {
				it.remove();
			}
		}
	}

	/** 안전지대 즉사기: 초록 원 밖이면 999 피해. */
	private void ultimate(ServerLevel level, List<ServerPlayer> players) {
		if (players.isEmpty()) {
			return;
		}
		List<Vec3> safe = new ArrayList<>();
		if (def.gimmick().kind() == GimmickKind.RODS && !placed.isEmpty()) {
			for (PlacedBlock b : placed) {
				safe.add(Vec3.atBottomCenterOf(b.pos));
			}
		} else {
			for (int i = 0; i < def.ultimate().safeCount(); i++) {
				double a = mob.getRandom().nextDouble() * Math.PI * 2;
				double r = 6 + mob.getRandom().nextDouble() * 6;
				Vec3 at = Vec3.atBottomCenterOf(home).add(Math.cos(a) * r, 0, Math.sin(a) * r);
				safe.add(new Vec3(at.x, groundY(level, at), at.z));
			}
		}
		double safeR = def.gimmick().kind() == GimmickKind.RODS ? 2.0 : 3.0;
		announce(players, Component.translatable("message.wildrpg.boss.ult." + def.id()), Component.translatable("message.wildrpg.boss.ult_sub"));
		sound(SoundEvents.WITHER_SPAWN, 1.5F, 0.7F);
		Telegraph t = new Telegraph(Zone.circle(mob.position(), 0.1), 70, 0, p -> {
		});
		t.safe = safe;
		t.safeRadius = safeR;
		t.after = () -> {
			for (ServerPlayer p : playersNear(level, SIGHT)) {
				boolean ok = false;
				for (Vec3 s : safe) {
					if (Zone.circle(s, safeR).contains(p.position())) {
						ok = true;
					}
				}
				if (!ok) {
					p.hurtServer(level, mob.damageSources().magic(), 999);
				}
			}
			if (def.theme() == Theme.STORM) {
				for (int i = 0; i < 8; i++) {
					lightning(level, mob.position().add(rand(12), 0, rand(12)));
				}
			}
			burst(ParticleTypes.EXPLOSION_EMITTER, 3);
			sound(SoundEvents.GENERIC_EXPLODE.value(), 2.0F, 0.6F);
		};
		t.zone = new Zone.Safe(safe, safeR, mob.position());
		pending.add(t);
	}

	// ---------- 기믹 ----------

	private void tickGimmick(ServerLevel level, List<ServerPlayer> players) {
		GimmickKind kind = def.gimmick().kind();
		if (kind == GimmickKind.NONE || kind == GimmickKind.TWINS || phase < def.gimmick().phase()) {
			return;
		}
		if (!gimmickStarted) {
			gimmickStarted = true;
			gimmickTimer = 0;
			startGimmick(level, players);
		}
		// 부서진 블록 정리
		placed.removeIf(b -> !level.getBlockState(b.pos).is(b.block));
		for (PlacedBlock b : placed) {
			if (age % 6 == 0) {
				level.sendParticles(themeParticle(), b.pos.getX() + 0.5, b.pos.getY() + 1.2, b.pos.getZ() + 0.5, 3, 0.3, 0.4, 0.3, 0.01);
				level.sendParticles(new DustParticleOptions(def.tint(), 1.5F),
						b.pos.getX() + 0.5, b.pos.getY() + 2.5, b.pos.getZ() + 0.5, 4, 0.1, 1.0, 0.1, 0);
			}
		}
		gimmickTimer++;
		switch (kind) {
			case CORES -> {
				if (!placed.isEmpty()) {
					if (age % 20 == 0) {
						mob.heal(mob.getMaxHealth() * 0.01F);
					}
					if (gimmickTimer >= 500) {
						announce(players, Component.empty(), Component.translatable("message.wildrpg.boss.cores_burst"));
						for (ServerPlayer p : players) {
							p.hurtServer(level, mob.damageSources().magic(), def.power() * 1.6F);
							p.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 1));
						}
						burst(ParticleTypes.SPORE_BLOSSOM_AIR, 120);
						gimmickTimer = 0;
					}
				} else if (gimmickTimer >= 900) {
					startGimmick(level, players);
				}
			}
			case SEALS, VENTS -> {
				if (placed.isEmpty() && gimmickTimer >= 900) {
					startGimmick(level, players);
				}
			}
			case ADDS_SHIELD -> {
				if (age % 10 == 0 && liveAdds() > 0) {
					for (UUID id : adds) {
						if (level.getEntity(id) instanceof LivingEntity add && add.isAlive()) {
							beam(level, mob.position().add(0, 1.5, 0), add.position().add(0, 1, 0));
						}
					}
				}
				int respawn = def.id().equals("deepslate_skeleton_lord") ? (phase >= 2 ? 500 : 900) : 900;
				if (liveAdds() == 0 && gimmickTimer >= respawn) {
					startGimmick(level, players);
				}
			}
			case LANTERNS -> {
				if (exposedTicks > 0) {
					exposedTicks--;
					mob.setGlowingTag(exposedTicks > 0);
				}
				if (placed.size() < lanternsBefore) {
					exposedTicks = 200;
					mob.setGlowingTag(true);
					announce(players, Component.empty(), Component.translatable("message.wildrpg.boss.exposed"));
					sound(SoundEvents.AMETHYST_BLOCK_CHIME, 2.0F, 0.6F);
				}
				lanternsBefore = placed.size();
				if (placed.isEmpty() && gimmickTimer >= 600) {
					startGimmick(level, players);
				}
			}
			case RODS -> {
				if (placed.size() < def.gimmick().count()) {
					startGimmick(level, players);
				}
			}
			default -> {
			}
		}
	}

	private int lanternsBefore;

	private void startGimmick(ServerLevel level, List<ServerPlayer> players) {
		gimmickTimer = 0;
		BossDef.Gimmick g = def.gimmick();
		switch (g.kind()) {
			case CORES -> placeRing(level, Blocks.SHROOMLIGHT, g.count(), 8);
			case SEALS -> placeRing(level, Blocks.AMETHYST_BLOCK, g.count(), 9);
			case VENTS -> placeRing(level, Blocks.MAGMA_BLOCK, g.count(), 8);
			case LANTERNS -> {
				placeRing(level, Blocks.GLOWSTONE, g.count(), 9);
				lanternsBefore = placed.size();
			}
			case RODS -> {
				clearPlaced(level);
				placeRing(level, Blocks.LIGHTNING_ROD.weathering().pick(net.minecraft.world.level.block.WeatheringCopper.WeatherState.UNAFFECTED), g.count(), 10);
			}
			case ADDS_SHIELD -> summonAdds(level, g.count());
			default -> {
			}
		}
		if (g.kind() != GimmickKind.RODS || age > 40) {
			announce(players, Component.empty(), Component.translatable("message.wildrpg.boss.gimmick." + def.id()));
		}
	}

	private void placeRing(ServerLevel level, Block block, int count, double radius) {
		double offset = mob.getRandom().nextDouble() * Math.PI;
		for (int i = 0; i < count; i++) {
			double a = offset + i * Math.PI * 2 / count;
			int x = Mth.floor(home.getX() + Math.cos(a) * radius);
			int z = Mth.floor(home.getZ() + Math.sin(a) * radius);
			int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
			BlockPos pos = new BlockPos(x, y, z);
			BlockState old = level.getBlockState(pos);
			if (level.getBlockEntity(pos) != null || !old.canBeReplaced()) {
				pos = pos.above();
				old = level.getBlockState(pos);
			}
			level.setBlockAndUpdate(pos, block.defaultBlockState());
			placed.add(new PlacedBlock(pos, block, old));
		}
	}

	private void clearPlaced(ServerLevel level) {
		for (PlacedBlock b : placed) {
			if (level.getBlockState(b.pos).is(b.block)) {
				level.setBlockAndUpdate(b.pos, b.old.canBeReplaced() ? b.old : Blocks.AIR.defaultBlockState());
			}
		}
		placed.clear();
	}

	private int liveAdds() {
		if (!(mob.level() instanceof ServerLevel level)) {
			return 0;
		}
		int n = 0;
		for (UUID id : adds) {
			Entity e = level.getEntity(id);
			if (e instanceof LivingEntity le && le.isAlive() && !(e instanceof net.minecraft.world.entity.ambient.Bat)) {
				n++;
			}
		}
		return n;
	}

	private void summonAdds(ServerLevel level, int count) {
		String type = def.gimmick().addType().isEmpty() ? "minecraft:zombie" : def.gimmick().addType();
		EntityType<?> et = BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse(type));
		adds.removeIf(id -> !(level.getEntity(id) instanceof LivingEntity le && le.isAlive()));
		sound(SoundEvents.EVOKER_PREPARE_SUMMON, 1.5F, 0.9F);
		for (int i = 0; i < count; i++) {
			Entity e = et.create(level, EntitySpawnReason.MOB_SUMMONED);
			if (e instanceof Mob add) {
				double a = i * Math.PI * 2 / count;
				Vec3 at = mob.position().add(Math.cos(a) * 3, 0, Math.sin(a) * 3);
				add.setPos(at.x, groundY(level, at), at.z);
				add.addTag(ADD_TAG);
				add.setPersistenceRequired();
				level.addFreshEntity(add);
				adds.add(add.getUUID());
				level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, at.x, at.y + 1, at.z, 15, 0.3, 0.6, 0.3, 0.02);
			}
		}
	}

	@SuppressWarnings("unchecked")
	private void spawnDecoys(ServerLevel level, int count) {
		sound(SoundEvents.ILLUSIONER_MIRROR_MOVE, 2.0F, 1.0F);
		List<Vec3> spots = new ArrayList<>();
		for (int i = 0; i <= count; i++) {
			double a = i * Math.PI * 2 / (count + 1) + mob.getRandom().nextDouble();
			Vec3 at = Vec3.atBottomCenterOf(home).add(Math.cos(a) * 7, 0, Math.sin(a) * 7);
			spots.add(new Vec3(at.x, groundY(level, at), at.z));
		}
		java.util.Collections.shuffle(spots);
		Vec3 real = spots.removeFirst();
		for (Vec3 at : spots) {
			Entity e = ((EntityType<? extends Entity>) mob.getType()).create(level, EntitySpawnReason.MOB_SUMMONED);
			if (e instanceof Mob copy && copy instanceof WildBoss wb) {
				wb.brain().makeDecoy();
				copy.setPos(at.x, at.y, at.z);
				copy.setHealth(copy.getMaxHealth());
				level.addFreshEntity(copy);
				level.sendParticles(ParticleTypes.CLOUD, at.x, at.y + 1, at.z, 20, 0.4, 0.8, 0.4, 0.02);
			}
		}
		blinkTo(level, real);
	}

	// ---------- 쌍둥이 ----------

	/** 짝이 쓰러짐: 광폭화하고 10초 안에 못 잡으면 짝을 50% 체력으로 부활. */
	void partnerDown(Mob dead, List<UUID> theirParticipants) {
		for (UUID id : theirParticipants) {
			if (!participants.contains(id)) {
				participants.add(id);
			}
		}
		partnerDownAt = dead.position();
		partnerDownType = BuiltInRegistries.ENTITY_TYPE.getKey(dead.getType()).toString();
		reviveTimer = 200;
		enraged = true;
		bar.setColor(BossEvent.BossBarColor.RED);
		mob.addEffect(new MobEffectInstance(MobEffects.SPEED, 400, 1));
		List<ServerPlayer> players = playersNear((ServerLevel) mob.level(), SIGHT);
		announce(players, Component.translatable("message.wildrpg.boss.twin_down_title"), Component.translatable("message.wildrpg.boss.twin_down_sub"));
		sound(SoundEvents.WITHER_SPAWN, 1.5F, 1.2F);
	}

	private void tickTwins(ServerLevel level) {
		if (reviveTimer <= 0) {
			return;
		}
		if (reviveTimer % 20 == 0) {
			level.sendParticles(new DustParticleOptions(def.tint(), 2.0F), partnerDownAt.x, partnerDownAt.y + 1, partnerDownAt.z, 20, 0.4, 0.8, 0.4, 0);
		}
		if (--reviveTimer == 0) {
			EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse(partnerDownType));
			Entity e = type.create(level, EntitySpawnReason.MOB_SUMMONED);
			if (e instanceof Mob twin && twin instanceof WildBoss wb) {
				twin.setPos(partnerDownAt.x, partnerDownAt.y, partnerDownAt.z);
				twin.setHealth(twin.getMaxHealth() * 0.5F);
				wb.brain().partner = mob.getUUID();
				wb.brain().home = home;
				level.addFreshEntity(twin);
				partner = twin.getUUID();
				enraged = age >= def.enrageTicks();
				announce(playersNear(level, SIGHT), Component.empty(), Component.translatable("message.wildrpg.boss.twin_revived"));
				burst(ParticleTypes.END_ROD, 60);
			}
		}
	}

	/** 쌍둥이 소환 때 서로 묶기. */
	public static void link(Mob a, Mob b) {
		if (a instanceof WildBoss wa && b instanceof WildBoss wb) {
			wa.brain().partner = b.getUUID();
			wb.brain().partner = a.getUUID();
		}
	}

	// ---------- 도우미 ----------

	private void announce(List<ServerPlayer> players, Component title, Component sub) {
		for (ServerPlayer p : players) {
			p.connection.send(new ClientboundSetTitleTextPacket(title));
			p.connection.send(new ClientboundSetSubtitleTextPacket(sub));
		}
	}

	private void pullAll(List<ServerPlayer> players, double range, int ticks) {
		for (ServerPlayer p : players) {
			if (p.distanceToSqr(mob) < range * range) {
				Vec3 to = mob.position().subtract(p.position()).normalize().scale(0.9);
				push(p, to.x, 0.25, to.z);
			}
		}
	}

	private static void push(ServerPlayer p, double x, double y, double z) {
		p.push(x, y, z);
		p.connection.send(new ClientboundSetEntityMotionPacket(p));
	}

	private void blinkTo(ServerLevel level, Vec3 to) {
		burst(ParticleTypes.REVERSE_PORTAL, 30);
		mob.teleportTo(to.x, groundY(level, to), to.z);
		sound(SoundEvents.ENDERMAN_TELEPORT, 1.2F, 0.7F);
		burst(ParticleTypes.PORTAL, 30);
	}

	private void lightning(ServerLevel level, Vec3 at) {
		LightningBolt bolt = EntityTypes.LIGHTNING_BOLT.create(level, EntitySpawnReason.TRIGGERED);
		if (bolt != null) {
			bolt.setVisualOnly(true);
			bolt.setPos(at.x, groundY(level, at), at.z);
			level.addFreshEntity(bolt);
		}
	}

	private void lineBurst(ServerLevel level, Vec3 from, Vec3 dir, float len) {
		for (int i = 1; i < len; i += 2) {
			Vec3 p = from.add(dir.scale(i));
			level.sendParticles(themeParticle(), p.x, p.y + 0.5, p.z, 4, 0.4, 0.3, 0.4, 0.02);
		}
	}

	private void beam(ServerLevel level, Vec3 a, Vec3 b) {
		Vec3 d = b.subtract(a);
		int steps = (int) (d.length() * 2);
		for (int i = 0; i < steps; i++) {
			Vec3 p = a.add(d.scale(i / (double) steps));
			level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, p.x, p.y, p.z, 1, 0, 0, 0, 0);
		}
	}

	private void ambient(ServerLevel level) {
		if (age % 5 == 0) {
			level.sendParticles(themeParticle(), mob.getX(), mob.getY() + mob.getBbHeight() * 0.6, mob.getZ(),
					decoy ? 1 : 3, mob.getBbWidth() * 0.4, mob.getBbHeight() * 0.3, mob.getBbWidth() * 0.4, 0.01);
		}
		// 분신 구별: 진짜 서리 술사만 발밑에 눈송이
		if (!decoy && def.theme() == Theme.FROST && age % 4 == 0) {
			level.sendParticles(ParticleTypes.SNOWFLAKE, mob.getX(), mob.getY() + 0.1, mob.getZ(), 2, 0.3, 0, 0.3, 0);
		}
	}

	private void burst(ParticleOptions particle, int count) {
		if (mob.level() instanceof ServerLevel level) {
			level.sendParticles(particle, mob.getX(), mob.getY() + mob.getBbHeight() / 2, mob.getZ(), count,
					mob.getBbWidth(), mob.getBbHeight() / 2, mob.getBbWidth(), 0.05);
		}
	}

	private void sound(SoundEvent sound, float volume, float pitch) {
		mob.level().playSound(null, mob.getX(), mob.getY(), mob.getZ(), sound, SoundSource.HOSTILE, volume, pitch);
	}

	ParticleOptions themeParticle() {
		return switch (def.theme()) {
			case MOSS -> ParticleTypes.SPORE_BLOSSOM_AIR;
			case FROST -> ParticleTypes.SNOWFLAKE;
			case LAVA -> ParticleTypes.LAVA;
			case VOID, ECLIPSE -> ParticleTypes.REVERSE_PORTAL;
			case SWAMP -> ParticleTypes.ITEM_SLIME;
			case SAND -> ParticleTypes.WHITE_ASH;
			case DEEP -> ParticleTypes.BUBBLE_POP;
			case SOUL -> ParticleTypes.SOUL_FIRE_FLAME;
			case STORM -> ParticleTypes.ELECTRIC_SPARK;
			case BONE -> ParticleTypes.ASH;
			case BLOOD -> ParticleTypes.CRIMSON_SPORE;
			case NEBULA -> ParticleTypes.END_ROD;
		};
	}

	private double rand(double r) {
		return (mob.getRandom().nextDouble() * 2 - 1) * r;
	}

	private static Vec3 flat(Vec3 v) {
		Vec3 f = new Vec3(v.x, 0, v.z);
		return f.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : f.normalize();
	}

	static double groundY(ServerLevel level, Vec3 at) {
		int x = Mth.floor(at.x);
		int z = Mth.floor(at.z);
		int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
		// 동굴 안에서는 지표면이 아니라 근처 바닥을 씀
		if (top > at.y + 6) {
			BlockPos p = BlockPos.containing(at);
			for (int i = 0; i < 8; i++) {
				if (!level.getBlockState(p.below()).isAir() && level.getBlockState(p).isAir()) {
					return p.getY();
				}
				p = level.getBlockState(p).isAir() ? p.below() : p.above();
			}
			return at.y;
		}
		return top;
	}

	// ---------- 내부 자료 ----------

	private static final class Telegraph {
		Zone zone;
		int ticks;
		final float damage;
		final Consumer<ServerPlayer> onHit;
		Runnable after;
		LivingEntity follow;
		int lockAt = 0;
		List<Vec3> safe;
		double safeRadius;

		Telegraph(Zone zone, int ticks, float damage, Consumer<ServerPlayer> onHit) {
			this.zone = zone;
			this.ticks = ticks;
			this.damage = damage;
			this.onHit = onHit;
		}
	}

	private static final class Pool {
		final Vec3 at;
		final double radius;
		int ticks;
		final float damage;

		Pool(Vec3 at, double radius, int ticks, float damage) {
			this.at = at;
			this.radius = radius;
			this.ticks = ticks;
			this.damage = damage;
		}
	}

	private record PlacedBlock(BlockPos pos, Block block, BlockState old) {
	}

}
