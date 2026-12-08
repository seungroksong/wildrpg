package com.wildrpg.mixin;

import com.wildrpg.event.EliteMobs;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.level.ServerLevelAccessor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Mob.class)
public abstract class MobMixin {
	// 정예 몹은 자연 스폰에서만 (스포너·알·명령어 제외)
	@Inject(method = "finalizeSpawn", at = @At("TAIL"))
	private void wildrpg$rollElite(ServerLevelAccessor level, DifficultyInstance difficulty, EntitySpawnReason reason,
			SpawnGroupData data, CallbackInfoReturnable<SpawnGroupData> cir) {
		if (reason == EntitySpawnReason.NATURAL || reason == EntitySpawnReason.CHUNK_GENERATION) {
			EliteMobs.onNaturalSpawn((Mob) (Object) this);
		}
	}
}
