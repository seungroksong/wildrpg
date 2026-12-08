package com.wildrpg.client.voxel;

import com.mojang.blaze3d.vertex.PoseStack;
import com.wildrpg.registry.ModAttachments;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Items;

/**
 * 플레이어가 입은 머리·얼굴·등·허리 꾸미기를 복셀 모델로 그림.
 * 꾸미기 모델은 플레이어 몸 기준 좌표(발 y=0, 머리 24~32)로 그려져 있고, 이름이 head/face 로 시작하는 탭은 머리를, 나머지는 몸통을 따라 움직임.
 * 모델 뼈 이름 규칙(wing_l/r 날갯짓, tail0.. 꼬리 흔들기, orbit 회전 등)은 보스·탈것과 같이 VoxelModel 이 처리.
 */
public final class CosmeticLayer extends RenderLayer<AvatarRenderState, PlayerModel> {
	private final VoxelRenderState anim = new VoxelRenderState();
	/** 틱 기준으로 보간해 렌더링 FPS에 따라 날개 전환 속도가 바뀌지 않게 한다. */
	private final Map<Entity, WingPose> spread = new WeakHashMap<>();

	private record WingPose(float ageInTicks, float spread) {
	}

	public CosmeticLayer(RenderLayerParent<AvatarRenderState, PlayerModel> parent) {
		super(parent);
	}

	@Override
	public void submit(PoseStack pose, SubmitNodeCollector out, int light, AvatarRenderState s, float yRot, float xRot) {
		if (s.isInvisible) {
			return;
		}
		Minecraft mc = Minecraft.getInstance();
		Entity e = mc.level == null ? null : mc.level.getEntity(s.id);
		if (e == null) {
			return;
		}
		List<String> worn = e.getAttachedOrElse(ModAttachments.WORN, List.of());
		if (worn.isEmpty()) {
			return;
		}
		anim.ageInTicks = s.ageInTicks;
		anim.walkAnimationPos = s.walkAnimationPos;
		anim.walkAnimationSpeed = s.walkAnimationSpeed;
		boolean airborne = !e.onGround() || e.isSprinting() || (e instanceof LivingEntity le && le.isFallFlying());
		float target = airborne ? 1F : 0F;
		WingPose previous = spread.get(e);
		float current = target;
		if (previous != null) {
			float elapsed = Math.max(0F, s.ageInTicks - previous.ageInTicks());
			// 60 FPS에서 쓰던 프레임당 0.88 잔여 비율을 게임 틱(초당 20)으로 환산.
			current += (previous.spread() - target) * (float) Math.pow(0.88, elapsed * 3F);
		}
		spread.put(e, new WingPose(s.ageInTicks, current));
		anim.spread = current;
		// 겉날개(엘리트라)를 입었으면 등 꾸미기는 숨김 (기획서 12-1 겉날개 충돌)
		boolean elytra = e instanceof LivingEntity le2 && le2.getItemBySlot(EquipmentSlot.CHEST).is(Items.ELYTRA);
		for (String id : worn) {
			if (!VoxelRenderer.exists(id)) {
				continue;
			}
			VoxelModel model = VoxelRenderer.get(id);
			if (elytra && model.onBack) {
				continue;
			}
			ModelPart follow = model.onHead ? getParentModel().head : getParentModel().body;
			pose.pushPose();
			follow.translateAndRotate(pose);
			out.submitModel(model, anim, pose, RenderTypes.entityCutout(VoxelRenderer.texture(id, false)), light, OverlayTexture.NO_OVERLAY, s.outlineColor);
			if (model.glow) {
				out.order(1).submitModel(model, anim, pose, RenderTypes.eyes(VoxelRenderer.texture(id, true)), light, OverlayTexture.NO_OVERLAY, s.outlineColor);
			}
			pose.popPose();
		}
	}
}
