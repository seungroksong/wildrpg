package com.wildrpg.boss;

import net.minecraft.world.entity.monster.ElderGuardian;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;

/** 보스 뼈대: 바닐라 ElderGuardian (모양·애니메이션은 바닐라, 전투는 BossBrain). 자동 생성 — gen 스크립트 대신 손으로 고쳐도 됨. */
public class BossElderGuardian extends ElderGuardian implements WildBoss {
	private final BossBrain brain;

	public BossElderGuardian(EntityType<? extends ElderGuardian> type, Level level) {
		super(type, level);
		this.brain = new BossBrain(this, BossRegistry.defOf(type));
		this.setPersistenceRequired();
		this.xpReward = 60;
		// Entity는 속성이 초기화되기 전 타입의 기본 크기로 첫 히트박스를 만든다.
		refreshDimensions();
	}

	public static AttributeSupplier.Builder attributes() {
		return ElderGuardian.createAttributes();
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
