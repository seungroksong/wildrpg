package com.wildrpg.client.mixin;

import com.wildrpg.client.elite.EliteLook;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(LivingEntityRenderState.class)
public abstract class LivingEntityRenderStateMixin implements EliteLook.Holder {
	@Unique
	private final ItemStackRenderState wildrpg$crown = new ItemStackRenderState();
	@Unique
	private final ItemStackRenderState wildrpg$ring = new ItemStackRenderState();

	@Override
	public ItemStackRenderState wildrpg$crown() {
		return wildrpg$crown;
	}

	@Override
	public ItemStackRenderState wildrpg$ring() {
		return wildrpg$ring;
	}
}
