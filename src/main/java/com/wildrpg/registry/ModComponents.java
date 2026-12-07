package com.wildrpg.registry;

import com.mojang.serialization.Codec;
import com.wildrpg.WildRpgMod;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.codec.ByteBufCodecs;

/** 아이템에 붙는 데이터. 강화 단계(+0~+10)를 장비 자체에 저장합니다. */
public final class ModComponents {
	public static final DataComponentType<Integer> ENHANCE_LEVEL = Registry.register(
			BuiltInRegistries.DATA_COMPONENT_TYPE,
			WildRpgMod.id("enhance_level"),
			DataComponentType.<Integer>builder().persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT).build()
	);

	private ModComponents() {
	}

	public static void init() {
	}
}
