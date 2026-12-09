package com.wildrpg.client.elite;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.wildrpg.WildRpgMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * 정예 몹 외형: 머리 위에 떠서 도는 특성 왕관 + 발밑에서 도는 특성 고리 (모델 wildrpg:elite/&lt;특성&gt;_crown|_ring).
 * 특성은 서버가 붙인 이름표의 번역 키 "elite.wildrpg.&lt;특성&gt;" 로 알아냄 (따로 동기화 안 함).
 */
public final class EliteLook {
	/** LivingEntityRenderState 에 붙이는 칸 (믹스인으로 구현). */
	public interface Holder {
		ItemStackRenderState wildrpg$crown();

		ItemStackRenderState wildrpg$ring();
	}

	private static final String KEY = "elite.wildrpg.";

	private EliteLook() {
	}

	public static void extract(LivingEntity entity, LivingEntityRenderState state) {
		Holder h = (Holder) state;
		h.wildrpg$crown().clear();
		h.wildrpg$ring().clear();
		String trait = trait(entity.getCustomName());
		if (trait == null) {
			return;
		}
		var resolver = Minecraft.getInstance().getItemModelResolver();
		resolver.updateForNonLiving(h.wildrpg$crown(), model(trait + "_crown"), ItemDisplayContext.FIXED, entity);
		resolver.updateForNonLiving(h.wildrpg$ring(), model(trait + "_ring"), ItemDisplayContext.FIXED, entity);
	}

	private static ItemStack model(String name) {
		ItemStack stack = new ItemStack(Items.STICK);
		stack.set(DataComponents.ITEM_MODEL, WildRpgMod.id("elite/" + name));
		return stack;
	}

	private static String trait(Component name) {
		if (name == null) {
			return null;
		}
		if (name.getContents() instanceof TranslatableContents t && t.getKey().startsWith(KEY)) {
			return t.getKey().substring(KEY.length());
		}
		for (Component c : name.getSiblings()) {
			String found = trait(c);
			if (found != null) {
				return found;
			}
		}
		return null;
	}

	/** 포즈 원점 = 몹 발밑 (몸 회전 전). 모델은 가운데 (8,8,8) 기준 1/16 블록. */
	public static void submit(LivingEntityRenderState state, PoseStack pose, SubmitNodeCollector out) {
		Holder h = (Holder) state;
		if (h.wildrpg$ring().isEmpty() || state.isInvisible) {
			return;
		}
		float age = state.ageInTicks;
		float w = state.boundingBoxWidth;
		// 고리: 반지름 10px(0.625) → 몹 폭보다 조금 넓게
		pose.pushPose();
		pose.translate(0, 0.03, 0);
		float ring = (w * 0.6F + 0.45F) / 0.625F;
		pose.scale(ring, ring, ring);
		pose.rotateDegrees(Axis.YP, age * 1.5F);
		h.wildrpg$ring().submit(pose, out, state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
		pose.popPose();
		// 왕관: 띠 반지름 약 5px(0.31) → 머리 폭(대략 몹 폭)에 맞춤, 위아래로 둥실 + 천천히 회전
		pose.pushPose();
		float crown = Math.clamp(w / 0.6F, 0.8F, 1.6F);
		pose.translate(0, state.boundingBoxHeight + 0.2F * crown + Math.sin(age * 0.08F) * 0.06F, 0);
		pose.scale(crown, crown, crown);
		pose.rotateDegrees(Axis.YP, age * 2F);
		h.wildrpg$crown().submit(pose, out, state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
		pose.popPose();
	}
}
