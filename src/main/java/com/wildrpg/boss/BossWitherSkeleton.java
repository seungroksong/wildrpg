package com.wildrpg.boss;

import net.minecraft.world.entity.monster.skeleton.WitherSkeleton;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;

/** 보스 뼈대: 바닐라 WitherSkeleton (모양·애니메이션은 바닐라, 전투는 BossBrain). 자동 생성 — gen 스크립트 대신 손으로 고쳐도 됨. */
public class BossWitherSkeleton extends WitherSkeleton implements WildBoss {
	private final BossBrain brain;

	public BossWitherSkeleton(EntityType<? extends WitherSkeleton> type, Level level) {
		super(type, level);
		this.brain = new BossBrain(this, BossRegistry.defOf(type));
		this.setPersistenceRequired();
		this.xpReward = 60;
	}

	public static AttributeSupplier.Builder attributes() {
		return net.minecraft.world.entity.monster.skeleton.AbstractSkeleton.createAttributes();
	}

	@Override
	public BossBrain brain() {
		return brain;
	}

	@Override
	protected void registerGoals() {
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
