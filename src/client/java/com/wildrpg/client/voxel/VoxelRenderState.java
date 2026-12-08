package com.wildrpg.client.voxel;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;

public class VoxelRenderState extends LivingEntityRenderState {
	public String model = "";
	/** 골렘 주먹 내려치기 남은 틱 (없으면 0). */
	public float attackTicks;
	/** 등 날개 꾸미기 펼침 정도: 0 = 반접힘(지상), 1 = 완전 전개(점프·낙하·활강·질주). */
	public float spread;
	/** 탈것이 갑옷(몸통 방어구 칸)을 입었는지: armor* 뼈를 보이게. */
	public boolean armored;
	public int armorColor = -1;
}
