package com.wildrpg.boss;

import net.minecraft.world.entity.monster.Witch;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;

/** 보스 뼈대: 바닐라 Witch (모양·애니메이션은 바닐라, 전투는 BossBrain). 자동 생성 — gen 스크립트 대신 손으로 고쳐도 됨. */
public class BossWitch extends Witch implements WildBoss {
	private final BossBrain brain;

	public BossWitch(EntityType<? extends Witch> type, Level level) {
		super(type, level);
		this.brain = new BossBrain(this, BossRegistry.defOf(type));
		this.setPersistenceRequired();
		this.xpReward = 60;
	}

	public static AttributeSupplier.Builder attributes() {
		return Witch.createAttributes();
	}

	@Override
	public BossBrain brain() {
		return brain;
	}

	@Override
	protected void registerGoals() {
		// 바닐라 마녀는 aiStep 에서 healRaidersGoal 필드를 씀: 만들어만 두고 목표에서는 빼야 서버가 안 터짐
		super.registerGoals();
		this.goalSelector.removeAllGoals(g -> true);
		this.targetSelector.removeAllGoals(g -> true);
		BossBrain.goals(this, this.goalSelector, this.targetSelector);
	}

	@Override
	protected void customServerAiStep(ServerLevel level) {
		super.customServerAiStep(level);
		brain.tick(level);
	}

	@Override
	public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
		float f = brain.filterDamage(source, amount);
		return f > 0 && super.hurtServer(level, source, f);
	}

	@Override
	public void die(DamageSource source) {
		brain.onDeath(source);
		super.die(source);
	}

	@Override
	public void remove(RemovalReason reason) {
		brain.cleanup();
		super.remove(reason);
	}

	@Override
	public boolean removeWhenFarAway(double distance) {
		return false;
	}
}
