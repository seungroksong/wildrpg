package com.wildrpg.client.voxel;

import com.mojang.blaze3d.vertex.PoseStack;
import com.wildrpg.WildRpgMod;
import com.wildrpg.collection.CompanionEntities;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.golem.IronGolem;

/**
 * 복셀 모델 렌더러. 모델 이름은 엔티티의 동기화 값(탈것·펫) 또는 고정값(보스).
 * 텍스처: textures/entity/voxel/&lt;id&gt;.png, 발광: &lt;id&gt;_glow.png (눈·수정·균열만, 어두운 곳에서도 빛남).
 */
public class VoxelRenderer<T extends Mob> extends MobRenderer<T, VoxelRenderState, VoxelModel> {
	private static final Map<String, Optional<VoxelModel>> MODELS = new HashMap<>();
	private final String fixed;

	public VoxelRenderer(EntityRendererProvider.Context ctx, String model, float shadow) {
		super(ctx, get(model), shadow);
		this.fixed = model;
		addLayer(new GlowLayer(this));
	}

	public static boolean exists(String id) {
		return MODELS.computeIfAbsent(id, k -> Optional.ofNullable(VoxelModel.load(k))).isPresent();
	}

	static VoxelModel get(String id) {
		if (!exists(id)) {
			throw new IllegalStateException("복셀 모델 없음: " + id);
		}
		return MODELS.get(id).get();
	}

	static Identifier texture(String id, boolean glow) {
		return WildRpgMod.id("textures/entity/voxel/" + id + (glow ? "_glow" : "") + ".png");
	}

	@Override
	public VoxelRenderState createRenderState() {
		return new VoxelRenderState();
	}

	@Override
	public void extractRenderState(T e, VoxelRenderState s, float partial) {
		super.extractRenderState(e, s, partial);
		String id = e instanceof CompanionEntities.Modelled m ? m.model() : "";
		s.model = id.isEmpty() || !exists(id) ? fixed : id;
		s.armored = e.isWearingBodyArmor();
		s.attackTicks = e instanceof IronGolem g && g.getAttackAnimationTick() > 0 ? g.getAttackAnimationTick() - partial : 0;
	}

	@Override
	public void submit(VoxelRenderState s, PoseStack pose, SubmitNodeCollector out, CameraRenderState camera) {
		this.model = get(s.model);
		super.submit(s, pose, out, camera);
	}

	@Override
	protected void scale(VoxelRenderState s, PoseStack pose) {
		if (model.scale != 1F) {
			pose.scale(model.scale, model.scale, model.scale);
		}
	}

	@Override
	public Identifier getTextureLocation(VoxelRenderState s) {
		return texture(s.model, false);
	}

	private static final class GlowLayer extends RenderLayer<VoxelRenderState, VoxelModel> {
		GlowLayer(VoxelRenderer<?> parent) {
			super(parent);
		}

		@Override
		public void submit(PoseStack pose, SubmitNodeCollector out, int light, VoxelRenderState s, float yRot, float xRot) {
			if (!getParentModel().glow || s.isInvisible) {
				return;
			}
			out.order(1).submitModel(getParentModel(), s, pose, RenderTypes.eyes(texture(s.model, true)), light, OverlayTexture.NO_OVERLAY, s.outlineColor);
		}
	}
}
