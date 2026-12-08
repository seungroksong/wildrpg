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
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.golem.IronGolem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.DyedItemColor;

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
		addLayer(new ArmorLayer(this));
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
		s.armorColor = s.armored ? armorColor(e.getItemBySlot(EquipmentSlot.BODY)) : -1;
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

	private static int armorColor(ItemStack stack) {
		if (stack.is(Items.LEATHER_HORSE_ARMOR)) {
			DyedItemColor dyed = stack.get(DataComponents.DYED_COLOR);
			return 0xFF000000 | (dyed == null ? 0xC29473 : dyed.rgb());
		}
		if (stack.is(Items.COPPER_HORSE_ARMOR)) {
			return 0xFFFF9B6F;
		}
		if (stack.is(Items.GOLDEN_HORSE_ARMOR)) {
			return 0xFFFFD260;
		}
		if (stack.is(Items.DIAMOND_HORSE_ARMOR)) {
			return 0xFF66F5E5;
		}
		if (stack.is(Items.NETHERITE_HORSE_ARMOR)) {
			return 0xFF85778F;
		}
		return -1;
	}

	private static final class ArmorLayer extends RenderLayer<VoxelRenderState, VoxelModel> {
		ArmorLayer(VoxelRenderer<?> parent) {
			super(parent);
		}

		@Override
		public void submit(PoseStack pose, SubmitNodeCollector out, int light, VoxelRenderState s, float yRot, float xRot) {
			VoxelModel model = getParentModel();
			if (!s.armored || !model.hasArmorPlates() || s.isInvisible) {
				return;
			}
			Identifier atlas = WildRpgMod.id("textures/entity/voxel/" + s.model + "_armor.png");
			out.submitModel(model, s, pose, RenderTypes.entityCutout(atlas), light, OverlayTexture.NO_OVERLAY,
					s.armorColor, null, s.outlineColor);
		}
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
