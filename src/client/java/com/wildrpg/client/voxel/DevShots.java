package com.wildrpg.client.voxel;

import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.world.entity.Entity;
import com.wildrpg.boss.BossDef;
import com.wildrpg.boss.BossDefs;
import java.util.List;

/**
 * 개발용: 환경변수 WILDRPG_DEVSHOTS 로 runClient 하면 월드 접속 뒤 빈 터를 만들고 모델을 하나씩 세워 찍은 다음 게임을 끔 (HUD 숨김).
 * 값이 1 이면 보스 전부, 아니면 쉼표로 적은 보스 id 만 (예: frost_lich,basalt_scorpion).
 * 결과는 run/screenshots/ 에 찍힌 순서대로 보스마다 넓게·가까이 두 장.
 */
public final class DevShots {
	private static final String ENV = System.getenv("WILDRPG_DEVSHOTS");
	private static final boolean ON = ENV != null;
	private static final List<String> BOSSES = ENV == null || ENV.equals("1")
			? BossDefs.ALL.stream().map(BossDef::id).filter(id -> !id.equals("eclipse_twin")).toList()
			: List.of(ENV.split(","));
	private static final int PER = 90;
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
		if (tick == 40) {
			x = mc.player.getBlockX();
			y = mc.player.getBlockY();
			z = mc.player.getBlockZ();
			cmd(mc, "gamemode creative");
			cmd(mc, "time set noon");
			cmd(mc, "weather clear");
			cmd(mc, "gamerule doMobSpawning false");
			cmd(mc, "fill " + (x - 16) + " " + y + " " + (z - 6) + " " + (x + 16) + " " + (y + 16) + " " + (z + 26) + " air");
			cmd(mc, "fill " + (x - 16) + " " + (y - 1) + " " + (z - 6) + " " + (x + 16) + " " + (y - 1) + " " + (z + 26) + " grass_block");
			return;
		}
		int t = tick - 60;
		if (t < 0) {
			return;
		}
		int i = t / PER;
		int k = t % PER;
		if (i >= BOSSES.size()) {
			if (k == 10) {
				mc.stop();
			}
			return;
		}
		String id = BOSSES.get(i);
		switch (k) {
			case 0 -> cmd(mc, "rpg admin summon " + id);
			case 5 -> {
				for (String type : types(id)) {
					cmd(mc, "data merge entity @e[type=wildrpg:" + type + ",limit=1] {NoAI:1b,NoGravity:1b}");
				}
				List<String> ts = types(id);
				for (int j = 0; j < ts.size(); j++) {
					double ox = ts.size() == 1 ? 0 : (j == 0 ? -2.2 : 2.2);
					cmd(mc, "tp @e[type=wildrpg:" + ts.get(j) + "] " + (x + 0.5 + ox) + " " + y + " " + (z + 12.5) + " 180 0");
				}
			}
			case 20 -> {
				float h = height(mc, id);
				double d = h * 1.5 + 3.5;
				view(mc, d * 0.55, h * 0.45 + 0.6, 12 - d * 0.85, 0, h * 0.5, 12);
			}
			case 50 -> {
				float h = height(mc, id);
				double d = h * 0.8 + 1.6;
				double fx = types(id).size() > 1 ? -2.2 : 0;
				view(mc, fx + d * 0.35, h * 0.7, 12 - d, fx, h * 0.7, 12);
			}
			case 80 -> {
				for (String type : types(id)) {
					cmd(mc, "kill @e[type=wildrpg:" + type + "]");
				}
				cmd(mc, "kill @e[type=!player,distance=..40]");
			}
			default -> {
			}
		}
	}

	private static List<String> types(String id) {
		return id.equals("nebula_eclipse_twins") ? List.of(id, "eclipse_twin") : List.of(id);
	}

	/** 세워 둔 보스 중 가장 큰 키 (크기 속성 포함). 못 찾으면 2. */
	private static float height(Minecraft mc, String id) {
		float h = 0;
		for (Entity e : mc.level.entitiesForRendering()) {
			if (e != mc.player && e.distanceToSqr(x + 0.5, y, z + 12.5) < 30) {
				h = Math.max(h, e.getBbHeight());
			}
		}
		return h > 0 ? h : 2;
	}

	/** 터 원점 기준 (dx,dy,dz) 에 서서 (fx,fy,fz) 를 바라보고 1인칭으로 찍음. */
	private static void view(Minecraft mc, double dx, double dy, double dz, double fx, double fy, double fz) {
		mc.player.getAbilities().flying = true;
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
