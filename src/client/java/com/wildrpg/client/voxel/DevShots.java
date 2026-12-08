package com.wildrpg.client.voxel;

import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;

/**
 * 개발용: 환경변수 WILDRPG_DEVSHOTS=1 로 runClient 하면 월드 접속 뒤 보스·펫·탈것을 불러 스크린샷을 찍고 게임을 끔.
 * run/screenshots/ 에 찍힌 순서대로 (보스+펫, 탈것 뒤, 탈것 앞) 복셀 모델이 게임 안에서 어떻게 보이는지 손 안 대고 확인하는 용도.
 */
public final class DevShots {
	private static final boolean ON = System.getenv("WILDRPG_DEVSHOTS") != null;
	private static int tick;

	private DevShots() {
	}

	public static void tick(Minecraft mc) {
		if (!ON || mc.player == null || mc.getConnection() == null) {
			return;
		}
		if (pending > 0 && --pending == 0) {
			Screenshot.grab(mc, false);
		}
		tick++;
		switch (tick) {
			case 60 -> {
				cmd(mc, "gamemode creative");
				cmd(mc, "time set noon");
				cmd(mc, "weather clear");
				mc.player.setXRot(-5);
			}
			case 70 -> cmd(mc, "rpg admin summon moss_colossus");
			case 150 -> shot(mc, CameraType.FIRST_PERSON);
			case 160 -> {
				cmd(mc, "kill @e[type=wildrpg:moss_colossus]");
				cmd(mc, "rpg admin equip spore_buddy");
			}
			case 240 -> shot(mc, CameraType.THIRD_PERSON_FRONT);
			case 250 -> cmd(mc, "rpg admin equip void_wyvern");
			case 330 -> shot(mc, CameraType.THIRD_PERSON_BACK);
			case 360 -> shot(mc, CameraType.THIRD_PERSON_FRONT);
			case 400 -> mc.stop();
			default -> {
			}
		}
	}

	private static void cmd(Minecraft mc, String c) {
		mc.getConnection().sendCommand(c);
	}

	/** 열린 창을 닫고 카메라를 바꾼 뒤 몇 틱 기다렸다 찍음. */
	private static void shot(Minecraft mc, CameraType camera) {
		mc.gui.setScreen(null);
		mc.options.setCameraType(camera);
		pending = 10;
	}

	private static int pending;

}
