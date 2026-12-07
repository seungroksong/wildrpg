package com.wildrpg.registry;

import com.wildrpg.WildRpgMod;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;

/** assets/wildrpg/sounds.json 의 이벤트 ID와 1:1로 맞춥니다. */
public final class ModSounds {
	public static final SoundEvent COIN_GAIN = register("coin.gain");
	public static final SoundEvent COIN_SPEND = register("coin.spend");
	public static final SoundEvent UI_TAB_SWITCH = register("ui.tab_switch");
	public static final SoundEvent UI_LOCKED_DENY = register("ui.locked_deny");
	public static final SoundEvent QUEST_COMPLETE = register("quest.complete");
	public static final SoundEvent SCROLL_RETURN = register("scroll.return");
	public static final SoundEvent FORGE_STRIKE = register("forge.strike");
	public static final SoundEvent FORGE_SUCCESS = register("forge.success");
	public static final SoundEvent FORGE_FAIL = register("forge.fail");

	private ModSounds() {
	}

	private static SoundEvent register(String path) {
		Identifier id = WildRpgMod.id(path);
		return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id));
	}

	public static void init() {
	}
}
