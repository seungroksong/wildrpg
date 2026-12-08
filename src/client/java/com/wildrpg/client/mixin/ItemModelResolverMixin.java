package com.wildrpg.client.mixin;

import com.wildrpg.WildRpgMod;
import com.wildrpg.collection.WeaponSkins;
import com.wildrpg.registry.ModAttachments;
import java.util.List;
import net.minecraft.client.renderer.item.ItemModel;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.ItemOwner;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(ItemModelResolver.class)
public abstract class ItemModelResolverMixin {
	@Shadow
	private ItemModel getItemModel(Identifier id) {
		throw new AssertionError();
	}

	// 모델만 고른다. vanilla는 원본 ItemStack으로 활 당기기와 손 애니메이션을 계산한다.
	@Redirect(method = "appendItemLayers", at = @At(value = "INVOKE", target =
			"Lnet/minecraft/client/renderer/item/ItemModelResolver;getItemModel(Lnet/minecraft/resources/Identifier;)Lnet/minecraft/client/renderer/item/ItemModel;"))
	private ItemModel wildrpg$resolveHeldModel(ItemModelResolver resolver, Identifier original,
			ItemStackRenderState renderState, ItemStack stack, ItemDisplayContext display, Level level, ItemOwner owner, int seed) {
		if ((display.firstPerson() || display == ItemDisplayContext.THIRD_PERSON_LEFT_HAND
				|| display == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND) && owner instanceof Player player) {
			for (String skin : player.getAttachedOrElse(ModAttachments.WORN, List.of())) {
				if (WeaponSkins.matches(skin, stack)) {
					return getItemModel(WildRpgMod.id("weapon_skin/" + skin));
				}
			}
		}
		return getItemModel(original);
	}
}
