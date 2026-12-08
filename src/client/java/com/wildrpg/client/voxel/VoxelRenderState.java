package com.wildrpg.client.voxel;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;

public class VoxelRenderState extends LivingEntityRenderState {
	public String model = "";
	/** 골렘 주먹 내려치기 남은 틱 (없으면 0). */
	public float attackTicks;
}
