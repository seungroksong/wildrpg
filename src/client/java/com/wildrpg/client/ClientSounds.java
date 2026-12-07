package com.wildrpg.client;

import com.wildrpg.registry.ModSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundEvent;

/** 화면 안에서만 들리는 UI 효과음. */
public final class ClientSounds {
	private ClientSounds() {
	}

	public static void play(SoundEvent sound, float pitch) {
		Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(sound, pitch));
	}

	public static void tabSwitch() {
		play(ModSounds.UI_TAB_SWITCH, 1.0F);
	}

	public static void deny() {
		play(ModSounds.UI_LOCKED_DENY, 1.0F);
	}
}
