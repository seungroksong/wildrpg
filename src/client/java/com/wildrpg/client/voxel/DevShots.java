package com.wildrpg.client.voxel;

import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;

/**
 * 개발용: 환경변수 WILDRPG_DEVSHOTS=1 로 runClient 하면 월드 접속 뒤 빈 터를 만들고 보스·탈것·펫을 세워
 * 넓게 한 장 + 가까이 한 장씩, 마지막에 탈것을 타고 앞뒤로 찍은 다음 게임을 끔 (HUD 숨김).
 * 결과는 run/screenshots/ 에 찍힌 순서대로: 보스 넓게·가까이, 와이번 넓게·가까이, 펫 가까이, 탈것 탄 뒤·앞.
 */
public final class DevShots {
	private static final boolean ON = System.getenv("WILDRPG_DEVSHOTS") != null;
	private static int tick;
	private static int pending;
	private static int x;
	private static int y;
	private static int z;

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
			case 40 -> {
				x = mc.player.getBlockX();
				y = mc.player.getBlockY();
				z = mc.player.getBlockZ();
				cmd(mc, "gamemode creative");
				cmd(mc, "time set noon");
				cmd(mc, "weather clear");
				cmd(mc, "fill " + (x - 14) + " " + y + " " + (z - 6) + " " + (x + 14) + " " + (y + 12) + " " + (z + 22) + " air");
				cmd(mc, "fill " + (x - 14) + " " + (y - 1) + " " + (z - 6) + " " + (x + 14) + " " + (y - 1) + " " + (z + 22) + " grass_block");
			}
			case 50 -> cmd(mc, "rpg admin summon moss_colossus");
			case 55 -> {
				cmd(mc, "data merge entity @e[type=wildrpg:moss_colossus,limit=1] {NoAI:1b}");
				cmd(mc, "tp @e[type=wildrpg:moss_colossus] " + x + " " + y + " " + (z + 12) + " 180 0");
			}
			case 70 -> view(mc, 7, 1, 2, 0, 2.6, 12);
			case 100 -> view(mc, 3.5, 2, 7, 0, 3.4, 12);
			case 130 -> {
				cmd(mc, "kill @e[type=wildrpg:moss_colossus]");
				cmd(mc, "summon wildrpg:flying_mount " + x + " " + (y + 1) + " " + (z + 12) + " {NoAI:1b,NoGravity:1b,Rotation:[180f,0f]}");
			}
			case 145 -> view(mc, 7, 3, 3, 0, 2.5, 12);
			case 175 -> view(mc, 4, 2.5, 4.5, 0, 3.5, 9);
			case 205 -> {
				cmd(mc, "kill @e[type=wildrpg:flying_mount]");
				cmd(mc, "summon wildrpg:pet " + x + " " + y + " " + (z + 5) + " {NoAI:1b,Rotation:[180f,0f]}");
			}
			case 215 -> view(mc, 1.3, -0.2, 2.8, 0, 0.6, 5);
			case 245 -> {
				cmd(mc, "kill @e[type=wildrpg:pet]");
				cmd(mc, "tp @s " + x + " " + y + " " + z + " 0 10");
				cmd(mc, "rpg admin equip void_wyvern");
			}
			case 300 -> shot(mc, CameraType.THIRD_PERSON_BACK);
			case 330 -> shot(mc, CameraType.THIRD_PERSON_FRONT);
			case 370 -> mc.stop();
			default -> {
			}
		}
	}

	/** 터 원점 기준 (dx,dy,dz) 에 서서 (fx,fy,fz) 를 바라보고 1인칭으로 찍음. */
	private static void view(Minecraft mc, double dx, double dy, double dz, double fx, double fy, double fz) {
		cmd(mc, "tp @s " + (x + 0.5 + dx) + " " + (y + dy) + " " + (z + 0.5 + dz) + " facing " + (x + 0.5 + fx) + " " + (y + fy) + " " + (z + 0.5 + fz));
		shot(mc, CameraType.FIRST_PERSON);
	}

	private static void cmd(Minecraft mc, String c) {
		mc.getConnection().sendCommand(c);
	}

	/** 열린 창을 닫고 HUD 를 숨긴 뒤 몇 틱 기다렸다 찍음. */
	private static void shot(Minecraft mc, CameraType camera) {
		mc.gui.setScreen(null);
		if (!mc.gui.hud.isHidden()) {
			mc.gui.hud.toggle();
		}
		mc.options.setCameraType(camera);
		pending = 12;
	}
}
