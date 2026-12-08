package com.wildrpg.client;

import com.wildrpg.boss.BossDef;
import com.wildrpg.boss.BossDefs;
import com.wildrpg.boss.BossEvoker;
import com.wildrpg.boss.BossRegistry;
import com.wildrpg.client.voxel.VoxelRenderer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.renderer.entity.ElderGuardianRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.EvokerRenderer;
import net.minecraft.client.renderer.entity.HuskRenderer;
import net.minecraft.client.renderer.entity.IronGolemRenderer;
import net.minecraft.client.renderer.entity.SkeletonRenderer;
import net.minecraft.client.renderer.entity.SpiderRenderer;
import net.minecraft.client.renderer.entity.StrayRenderer;
import net.minecraft.client.renderer.entity.VexRenderer;
import net.minecraft.client.renderer.entity.VindicatorRenderer;
import net.minecraft.client.renderer.entity.WitchRenderer;
import net.minecraft.client.renderer.entity.WitherSkeletonRenderer;
import net.minecraft.client.renderer.entity.state.EvokerRenderState;
import net.minecraft.client.renderer.entity.state.GuardianRenderState;
import net.minecraft.client.renderer.entity.state.IllagerRenderState;
import net.minecraft.client.renderer.entity.state.IronGolemRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.entity.state.SkeletonRenderState;
import net.minecraft.client.renderer.entity.state.VexRenderState;
import net.minecraft.client.renderer.entity.state.WitchRenderState;
import net.minecraft.client.renderer.entity.state.ZombieRenderState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.spider.Spider;

/** 보스 렌더러: 복셀 모델(assets/wildrpg/voxel/&lt;보스 id&gt;.json)이 있으면 그걸로, 없으면 아직 바닐라 뼈대 + 테마 색 (크기는 SCALE 속성으로). */
final class BossRenderers {
	private BossRenderers() {
	}

	static void init() {
		for (BossDef def : BossDefs.ALL) {
			int tint = 0xFF000000 | def.tint();
			if (VoxelRenderer.exists(def.id())) {
				reg(def, ctx -> new VoxelRenderer<>(ctx, def.id(), 1.0F));
				continue;
			}
			switch (def.base()) {
				case GOLEM -> reg(def, ctx -> new IronGolemRenderer(ctx) {
					@Override
					protected int getModelTint(IronGolemRenderState s) {
						return tint;
					}
				});
				case EVOKER -> reg(def, ctx -> new EvokerRenderer<BossEvoker>(ctx) {
					@Override
					protected int getModelTint(EvokerRenderState s) {
						return tint;
					}
				});
				case SPIDER -> reg(def, ctx -> new SpiderRenderer<Spider>(ctx) {
					@Override
					protected int getModelTint(LivingEntityRenderState s) {
						return tint;
					}
				});
				case WITHER_SKELETON -> reg(def, ctx -> new WitherSkeletonRenderer(ctx) {
					@Override
					protected int getModelTint(SkeletonRenderState s) {
						return tint;
					}
				});
				case WITCH -> reg(def, ctx -> new WitchRenderer(ctx) {
					@Override
					protected int getModelTint(WitchRenderState s) {
						return tint;
					}
				});
				case HUSK -> reg(def, ctx -> new HuskRenderer(ctx) {
					@Override
					protected int getModelTint(ZombieRenderState s) {
						return tint;
					}
				});
				case ELDER_GUARDIAN -> reg(def, ctx -> new ElderGuardianRenderer(ctx) {
					@Override
					protected int getModelTint(GuardianRenderState s) {
						return tint;
					}
				});
				case VEX -> reg(def, ctx -> new VexRenderer(ctx) {
					@Override
					protected int getModelTint(VexRenderState s) {
						return tint;
					}
				});
				case SKELETON -> reg(def, ctx -> new SkeletonRenderer(ctx) {
					@Override
					protected int getModelTint(SkeletonRenderState s) {
						return tint;
					}
				});
				case VINDICATOR -> reg(def, ctx -> new VindicatorRenderer(ctx) {
					@Override
					protected int getModelTint(IllagerRenderState s) {
						return tint;
					}
				});
				case STRAY -> reg(def, ctx -> new StrayRenderer(ctx) {
					@Override
					protected int getModelTint(SkeletonRenderState s) {
						return tint;
					}
				});
			}
		}
	}

	@SuppressWarnings("unchecked")
	private static <E extends Entity> void reg(BossDef def, EntityRendererProvider<E> provider) {
		EntityRendererRegistry.register((EntityType<? extends E>) BossRegistry.TYPES.get(def.id()), provider);
	}
}
