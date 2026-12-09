package com.wildrpg.client.voxel;

import com.wildrpg.boss.BossElderGuardian;
import com.wildrpg.collection.WeaponSkins;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.EntityHitResult;
import org.slf4j.LoggerFactory;
import net.minecraft.world.entity.Entity;
import com.wildrpg.boss.BossDef;
import com.wildrpg.boss.BossDefs;
import java.util.List;
import java.util.Locale;

/**
 * 개발용: 환경변수 WILDRPG_DEVSHOTS 로 runClient 하면 월드 접속 뒤 빈 터를 만들고 모델을 하나씩 세워 찍은 다음 게임을 끔 (HUD 숨김).
 * 값이 1 이면 보스 전부, 아니면 쉼표로 적은 것만: 보스 id, mount:<id>, pet:<id>, ride:<탈것 id>(타고 뒤·앞 3인칭), boss-back:<보스 id>(보스 뒷면), wear:<꾸미기 id>(다 벗고 그것만 입고 가까운 카메라로 앞·뒤 3인칭), wing:<등 꾸미기 id>(접힘·펼침 × 뒤 3/4·옆), mount:<id>+armor(철 말 갑옷 입혀서) (예: frost_lich,mount:dire_wolf).
 * wing-motion:<id> 는 지상·이륙·날갯짓·착지를, roll:<탈것 id>는 움직이는 전차를 연속 촬영한다.
 * weapon:<스킨 id>는 손에 든 아트(+tool은 비호환 곡괭이), hitbox:prismarine_kraken은 타격 범위 상부를 확인한다.
 * mount:<id>+armor_<재질>로 말 갑옷 재질을 지정할 수 있다.
 * 결과는 run/screenshots/ 에 저장한다.
 */
public final class DevShots {
	private static final String ENV = System.getenv("WILDRPG_DEVSHOTS");
	private static final boolean ON = ENV != null;
	private static final List<String> BOSSES = ENV == null || ENV.equals("1")
			? BossDefs.ALL.stream().map(BossDef::id).filter(id -> !id.equals("eclipse_twin")).toList()
			: List.of(ENV.split(","));
	private static final int PER = 110;
	/** NaN 이 아니면 매 틱 몸통·머리를 이 방향으로 고정 (카메라는 yRot 방향): 뒤 3/4·옆 모습을 찍으려고. */
	private static float body = Float.NaN;
	private static float camYaw;
	private static int tick;
	private static int pending;
	private static BossElderGuardian hitKraken;
	private static float krakenHealth;
	private static int x;
	private static int y;
	private static int z;

	private DevShots() {
	}

	public static void tick(Minecraft mc) {
		if (!ON || mc.player == null || mc.getConnection() == null || mc.getSingleplayerServer() == null) {
			return;
		}
		if (pending > 0 && --pending == 0) {
			Screenshot.grab(mc, false);
		}
		tick++;
		if (tick == 40) {
			mc.options.pauseOnLostFocus = false; // 창이 뒤로 가도 일시정지 메뉴가 안 뜨게
			x = mc.player.getBlockX();
			y = mc.player.getBlockY();
			z = mc.player.getBlockZ();
			cmd(mc, "gamemode creative");
			cmd(mc, "time set noon");
			cmd(mc, "weather clear");
			cmd(mc, "gamerule minecraft:spawn_mobs false");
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
		String viewId = BOSSES.get(i);
		boolean rearBoss = viewId.startsWith("boss-back:");
		String id = rearBoss ? viewId.substring("boss-back:".length()) : viewId;
		if (!Float.isNaN(body)) {
			mc.player.setYRot(camYaw);
			mc.player.yRotO = camYaw;
			mc.player.yBodyRot = mc.player.yBodyRotO = mc.player.yHeadRot = mc.player.yHeadRotO = body;
		}
		if (id.startsWith("wear:") || id.startsWith("wing:") || id.startsWith("wing-motion:")) {
			boolean motion = id.startsWith("wing-motion:");
			boolean wing = motion || id.startsWith("wing:");
			String cosmetic = id.substring(id.indexOf(':') + 1);
			switch (k) {
				case 0 -> {
					body = Float.NaN;
					cmd(mc, "tp @s " + (x + 0.5) + " " + y + " " + (z + 6.5) + " 160 10");
					setFlying(mc, false);
					cmd(mc, "rpg admin unequipall");
					boolean big = wing || id.endsWith("_wings") || id.endsWith("butterfly");
					cmd(mc, "attribute @s minecraft:camera_distance base set " + (big ? 2.6 : id.endsWith("_tail") ? 2.4 : 1.7));
				}
				case 8 -> {
					cmd(mc, "rpg admin equip " + cosmetic);
					// tp 직후 몸통이 늦게 돌아 날개가 비틀려 보이지 않게 고정
					body = 160;
					camYaw = 160;
				}
				default -> {
				}
			}
			if (motion) {
				wingMotion(mc, cosmetic, k);
				return;
			}
			if (!wing) {
				if (k == 30) {
					shot(mc, CameraType.THIRD_PERSON_FRONT);
				} else if (k == 55) {
					shot(mc, CameraType.THIRD_PERSON_BACK);
				}
				return;
			}
			// 접힘(땅) 뒤 3/4 · 옆 → 공중에 띄워 펼침 뒤 3/4 · 옆
			switch (k) {
				case 22, 70 -> pose(mc, 160, 35);
				case 40, 90 -> pose(mc, 160, 90);
				case 55 -> {
					body = Float.NaN;
					cmd(mc, "tp @s " + (x + 0.5) + " " + (y + 2) + " " + (z + 6.5) + " 160 10");
					mc.player.getAbilities().flying = true;
				}
				case 105 -> body = Float.NaN;
				default -> {
				}
			}
			return;
		}
		if (id.startsWith("weapon:")) {
			weapon(mc, id.substring(7), k);
			return;
		}
		if (id.equals("respawn")) {
			// 죽음 화면에서 '부활' 누른 것과 같음 (테스트용)
			if (k == 10 && mc.player != null && !mc.player.isAlive()) {
				mc.player.respawn();
			}
			return;
		}
		if (id.equals("here")) {
			// 지금 자리 그대로 HUD 켜고 1장
			if (k == 20) {
				prepareWeaponCamera(mc);
				pending = 1;
			}
			return;
		}
		if (id.startsWith("cmd:")) {
			// 촬영 준비용 명령 묶음 ('|' 로 구분), 사진은 안 찍음
			if (k == 0) {
				for (String c : id.substring(4).split("[|]")) {
					cmd(mc, c);
				}
			}
			return;
		}
		if (id.startsWith("at:") || id.startsWith("use:")) {
			atShot(mc, id.startsWith("use:"), id.substring(id.indexOf(':') + 1).split(":"), k);
			return;
		}
		if (id.startsWith("gui:")) {
			gui(mc, id.substring(4), k);
			return;
		}
		if (id.startsWith("block:")) {
			block(mc, id.substring(6), k);
			return;
		}
		if (id.startsWith("elite:")) {
			elite(mc, id.substring(6).split(":"), k);
			return;
		}
		if (id.equals("hitbox:prismarine_kraken")) {
			krakenHitbox(mc, k);
			return;
		}
		if (id.startsWith("roll:")) {
			wheelMotion(mc, id.substring(5), k);
			return;
		}
		if (id.startsWith("ride:")) {
			switch (k) {
				case 0 -> {
					cmd(mc, "tp @s " + (x + 0.5) + " " + y + " " + (z + 6.5) + " 0 10");
					mc.player.getAbilities().flying = false;
				}
				case 5 -> cmd(mc, "rpg admin equip " + id.substring(5));
				case 30 -> shot(mc, CameraType.THIRD_PERSON_BACK);
				case 55 -> shot(mc, CameraType.THIRD_PERSON_FRONT);
				case 80 -> {
					cmd(mc, "ride @s dismount");
					cmd(mc, "kill @e[type=!player,distance=..40]");
				}
				default -> {
				}
			}
			return;
		}
		switch (k) {
			case 0 -> {
				if (id.contains(":")) {
					String model = companionModel(id);
					String armor = armorItem(id);
					cmd(mc, "summon wildrpg:" + types(id).get(0) + " " + (x + 0.5) + " " + y + " " + (z + 12.5) + " {NoAI:1b,NoGravity:1b,Rotation:[180f,0f],Model:\"" + model
							+ "\"" + (armor == null ? "" : ",Tame:1b,equipment:{body:{id:\"minecraft:" + armor + "\",count:1}}") + "}");
				} else {
					cmd(mc, "rpg admin summon " + id);
				}
			}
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
				double d = h * 2.6 + 1;
				view(mc, d * 0.55, h * 0.6 + 0.5, 12 + (rearBoss ? 1 : -1) * d * 0.85, 0, h * 0.45, 12);
			}
			case 50 -> {
				float h = height(mc, id);
				boolean two = types(id).size() > 1;
				double d = h * 1.6 + 1.5 + (two ? 3 : 0);
				view(mc, d * 0.4, rearBoss ? h * 0.8 + 0.8 : h * 0.6, 12 + (rearBoss ? d : -d), 0, h * 0.5, 12);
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

	private static void wingMotion(Minecraft mc, String cosmetic, int k) {
		switch (k) {
			case 20 -> {
				aimWearer(mc, 160, 35);
				prepareCamera(mc, CameraType.THIRD_PERSON_BACK);
			}
			case 32 -> mc.options.keyJump.setDown(true);
			case 35 -> mc.options.keyJump.setDown(false);
			case 37 -> setFlying(mc, true);
			case 70 -> setFlying(mc, false);
			case 105 -> body = Float.NaN;
			default -> {
			}
		}
		if (k >= 28 && k <= 92 && k % 4 == 0) {
			motionFrame(mc, "wing", cosmetic, k);
		}
	}

	private static void wheelMotion(Minecraft mc, String model, int k) {
		String target = "@e[tag=wildrpg_devshots_roll,limit=1]";
		switch (k) {
			case 0 -> {
				body = Float.NaN;
				cmd(mc, "summon wildrpg:ground_mount " + (x - 1.5) + " " + y + " " + (z + 12.5)
						+ " {Tame:1b,Rotation:[-90f,0f],Model:\"" + model + "\",Tags:[\"wildrpg_devshots_roll\"]}");
			}
			case 12 -> {
				aim(mc, 0, 2.1, 5.75, 0, 1.1, 12);
				prepareCamera(mc, CameraType.FIRST_PERSON);
			}
			case 86 -> cmd(mc, "kill " + target);
			default -> {
			}
		}
		// 바닥 마찰로 멈추지 않도록 촬영 구간 동안 좌우 이동 속도를 유지한다.
		if (k >= 30 && k <= 63 && k % 2 == 0) {
			cmd(mc, "data merge entity " + target + " {Motion:[0.15d,0d,0d]}");
		}
		if (k >= 26 && k <= 70 && (k - 26) % 4 == 0) {
			motionFrame(mc, "roll", model, k);
		}
	}

	private static void setFlying(Minecraft mc, boolean flying) {
		if (mc.player.getAbilities().flying != flying) {
			mc.player.getAbilities().flying = flying;
			mc.player.onUpdateAbilities();
		}
	}

	private static void motionFrame(Minecraft mc, String kind, String id, int k) {
		String name = String.format(Locale.ROOT, "motion_%s_%s_%02d.png", kind, id.replaceAll("[^a-z0-9_]", "_"), k);
		Screenshot.grab(mc.gameDirectory, name, mc.gameRenderer.mainRenderTarget(), 1, ignored -> {});
	}

	private static String companionModel(String id) {
		int suffix = id.indexOf("+armor");
		return id.substring(id.indexOf(':') + 1, suffix < 0 ? id.length() : suffix);
	}

	private static String armorItem(String id) {
		int suffix = id.indexOf("+armor");
		if (!id.startsWith("mount:") || suffix < 0) {
			return null;
		}
		return switch (id.substring(suffix + 6)) {
			case "_leather" -> "leather_horse_armor";
			case "_copper" -> "copper_horse_armor";
			case "_golden" -> "golden_horse_armor";
			case "_diamond" -> "diamond_horse_armor";
			case "_netherite" -> "netherite_horse_armor";
			default -> "iron_horse_armor";
		};
	}

	private static void weapon(Minecraft mc, String shotId, int k) {
		boolean mismatched = shotId.endsWith("+tool");
		String skin = mismatched ? shotId.substring(0, shotId.length() - 5) : shotId;
		Item item = shotId.equals("off") ? Items.IRON_SWORD
				: mismatched ? Items.IRON_PICKAXE : WeaponSkins.example(skin);
		if (item == null) {
			return;
		}
		switch (k) {
			case 0 -> {
				setFlying(mc, false);
				cmd(mc, "rpg admin unequipall");
				cmd(mc, "tp @s " + (x + 0.5) + " " + y + " " + (z + 6.5) + " 160 8");
				cmd(mc, "attribute @s minecraft:camera_distance base set 2.5");
				cmd(mc, "item replace entity @s weapon.mainhand with " + BuiltInRegistries.ITEM.getKey(item));
			}
			case 8 -> {
				if (!skin.equals("off")) {
					cmd(mc, "rpg admin equip " + skin);
				}
			}
			case 32 -> {
				prepareWeaponCamera(mc);
				pending = 12;
			}
			case 53 -> {
				aimWearer(mc, 160, -27);
				shot(mc, CameraType.THIRD_PERSON_FRONT);
			}
			case 72 -> {
				if (item == Items.BOW) {
					prepareWeaponCamera(mc);
					mc.player.setXRot(8);
					mc.options.keyUse.setDown(true);
				}
			}
			case 92 -> {
				if (item == Items.BOW) {
					pending = 1;
				}
			}
			case 99 -> {
				mc.options.keyUse.setDown(false);
				body = Float.NaN;
			}
			default -> {
			}
		}
	}

	/**
	 * gui:<rpg 하위 명령>[><동작>=<값>] — /rpg 명령으로 화면을 열고(필요하면 동작 패킷 하나 보내고) 화면째 찍음.
	 * 예: gui:bank>bank_deposit=1000
	 */
	private static void gui(Minecraft mc, String spec, int k) {
		String[] parts = spec.split(">", 2);
		switch (k) {
			case 0 -> {
				cmd(mc, "rpg admin addcoins 5000");
				prepareWeaponCamera(mc);
			}
			case 10 -> cmd(mc, "rpg " + parts[0]);
			case 25 -> {
				if (parts.length > 1 && parts[1].startsWith("tab=")) {
					com.wildrpg.client.screen.CodexScreen.showTab(parts[1].substring(4));
				} else if (parts.length > 1) {
					String[] act = parts[1].split("=", 2);
					net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking.send(
							new com.wildrpg.network.Payloads.RpgAction(act[0], act.length > 1 ? act[1] : ""));
				}
			}
			case 45 -> pending = 1;
			case 60 -> mc.gui.setScreen(null);
			default -> {
			}
		}
	}

	/** block:<블록 id> — 블록을 3칸 앞에 놓고 비스듬히 가까이 1장. */
	private static void block(Minecraft mc, String blockId, int k) {
		switch (k) {
			case 0 -> cmd(mc, "setblock " + x + " " + y + " " + (z + 4) + " " + blockId);
			case 10 -> view(mc, 1.4, 2.0, 6.0, 0, -1.1, 4); // tp facing 은 발 기준이라 목표를 눈높이 차만큼 낮춤
			case 40 -> cmd(mc, "setblock " + x + " " + y + " " + (z + 4) + " air");
			default -> {
			}
		}
	}

	/** elite:<몹>:<특성> — 정예 몹을 5칸 앞에 세우고 근접 촬영 (이름표·파티클 확인). */
	private static void elite(Minecraft mc, String[] spec, int k) {
		String target = "@e[tag=wildrpg_elite,limit=1,sort=nearest]";
		switch (k) {
			case 0 -> {
				setFlying(mc, true);
				cmd(mc, "tp @s " + (x + 0.5) + " " + y + " " + (z + 10.5) + " 180 16");
				cmd(mc, "item replace entity @s weapon.mainhand with air");
				cmd(mc, "rpg admin elite " + spec[0] + " " + spec[1]);
			}
			case 4 -> {
				cmd(mc, "data merge entity " + target + " {NoAI:1b}");
				cmd(mc, "tp " + target + " " + (x + 0.5) + " " + y + " " + (z + 6.5) + " 0 0");
				cmd(mc, "effect give " + target + " fire_resistance infinite 0 true");
			}
			case 40 -> {
				// 발밑 고리부터 머리 위 왕관까지 다 들어오게 조금 뒤·위에서
				aim(mc, 1.2, 2.6, 11.0, 0, 1.0, 6.5);
				prepareWeaponCamera(mc); // 이름표는 HUD 를 켜야 보임
				pending = 12;
			}
			case 80 -> cmd(mc, "kill " + target);
			default -> {
			}
		}
	}

	/**
	 * at:<x>:<y>:<z>:<보는 x>:<y>:<z> — 지금 차원의 절대 좌표(눈 위치)에서 1인칭 1장 (로비 건물 촬영).
	 * use:... — 같은 자리에서 바라보는 블록을 우클릭하고 열린 화면째 1장.
	 */
	private static void atShot(Minecraft mc, boolean use, String[] a, int k) {
		switch (k) {
			case 0 -> {
				setFlying(mc, true);
				cmd(mc, "item replace entity @s weapon.mainhand with air");
				// tp facing 은 발 기준: 눈높이만큼 내려서 섬
				// 지금 있는 차원 기준 (로비면 먼저 cmd:lobby)
				cmd(mc, "tp @s " + a[0] + " " + (Double.parseDouble(a[1]) - 1.62) + " " + a[2]
						+ " facing " + a[3] + " " + (Double.parseDouble(a[4]) - 1.62) + " " + a[5]);
			}
			case 30 -> {
				if (use) {
					prepareWeaponCamera(mc);
					mc.options.keyUse.setDown(true);
				} else {
					shot(mc, CameraType.FIRST_PERSON);
				}
			}
			case 33 -> mc.options.keyUse.setDown(false);
			case 55 -> {
				if (use) {
					pending = 1;
				}
			}
			case 70 -> {
				if (use) {
					mc.gui.setScreen(null);
				}
			}
			default -> {
			}
		}
	}

	private static void prepareWeaponCamera(Minecraft mc) {
		prepareCamera(mc, CameraType.FIRST_PERSON);
		// 26.3에서는 HUD를 숨기면 1인칭 손도 그리지 않는다.
		mc.gui.hud.toggle();
		mc.gui.hud.getChat().clearMessages(false);
	}

	private static void krakenHitbox(Minecraft mc, int k) {
		switch (k) {
			case 0 -> {
				hitKraken = null;
				cmd(mc, "rpg admin summon prismarine_kraken");
			}
			case 5 -> {
				cmd(mc, "data merge entity @e[type=wildrpg:prismarine_kraken,limit=1] {NoAI:1b,NoGravity:1b}");
				cmd(mc, "tp @e[type=wildrpg:prismarine_kraken,limit=1] " + (x + 0.5) + " " + y + " " + (z + 12.5) + " 180 0");
				cmd(mc, "item replace entity @s weapon.mainhand with minecraft:iron_sword");
			}
			case 20 -> {
				setFlying(mc, true);
				// 시점을 기존 히트박스보다 높은 곳에 두고 수평으로 조준한다.
				cmd(mc, "tp @s " + (x + 0.5) + " " + (y + 1.61) + " " + (z + 9.15) + " 0 0");
				prepareWeaponCamera(mc);
				pending = 12;
			}
			case 38 -> {
				for (BossElderGuardian target : mc.level.getEntitiesOfClass(BossElderGuardian.class, mc.player.getBoundingBox().inflate(8))) {
					LoggerFactory.getLogger("wildrpg-devshots").info("Kraken box: {}. Scale: {}. Player eye: {}",
							target.getBoundingBox(), target.getScale(), mc.player.getEyePosition());
				}
				if (mc.hitResult instanceof EntityHitResult hit && hit.getEntity() instanceof BossElderGuardian kraken) {
					hitKraken = kraken;
					krakenHealth = kraken.getHealth();
					mc.gameMode.attack(mc.player, kraken);
				}
			}
			case 53 -> {
				boolean landed = hitKraken != null && hitKraken.getHealth() < krakenHealth;
				LoggerFactory.getLogger("wildrpg-devshots").info("Kraken upper mantle attack hit: {} ({} -> {})", landed,
						hitKraken == null ? null : krakenHealth, hitKraken == null ? null : hitKraken.getHealth());
				view(mc, 3.4, 3.2, 7.5, 0, 1.85, 12);
			}
			case 85 -> cmd(mc, "kill @e[type=wildrpg:prismarine_kraken]");
			default -> {
			}
		}
	}

	private static List<String> types(String id) {
		if (id.startsWith("mount:")) {
			String m = companionModel(id);
			return List.of(m.equals("void_wyvern") || m.equals("storm_griffon") ? "flying_mount" : "ground_mount");
		}
		if (id.startsWith("pet:")) {
			return List.of("pet");
		}
		return id.equals("nebula_eclipse_twins") ? List.of(id, "eclipse_twin") : List.of(id);
	}

	/** 촬영 거리를 정할 기준 높이. 전갈은 키보다 앞뒤 길이가 훨씬 길다. */
	private static float height(Minecraft mc, String id) {
		if (id.equals("basalt_scorpion")) {
			return 4.8F;
		}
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
		aim(mc, dx, dy, dz, fx, fy, fz);
		shot(mc, CameraType.FIRST_PERSON);
	}

	private static void aim(Minecraft mc, double dx, double dy, double dz, double fx, double fy, double fz) {
		mc.player.getAbilities().flying = true;
		// tp 는 발 위치: 눈높이(1.62)만큼 내려서 카메라가 dy 에 오게
		cmd(mc, "tp @s " + (x + 0.5 + dx) + " " + (y + Math.max(0, dy - 1.62)) + " " + (z + 0.5 + dz) + " facing " + (x + 0.5 + fx) + " " + (y + fy) + " " + (z + 0.5 + fz));
	}

	/** 몸은 bodyYaw 로 두고 카메라만 off 도 돌려 3인칭 뒤에서 찍음 (35 = 뒤 3/4, 90 = 옆). */
	private static void pose(Minecraft mc, float bodyYaw, float off) {
		aimWearer(mc, bodyYaw, off);
		shot(mc, CameraType.THIRD_PERSON_BACK);
	}

	private static void aimWearer(Minecraft mc, float bodyYaw, float off) {
		body = bodyYaw;
		camYaw = bodyYaw + off;
		mc.player.setXRot(12);
	}

	private static void cmd(Minecraft mc, String c) {
		mc.getConnection().sendCommand(c);
	}

	/** 열린 창을 닫고 HUD 를 숨긴 뒤 몇 틱 기다렸다 찍음. */
	private static void shot(Minecraft mc, CameraType camera) {
		prepareCamera(mc, camera);
		pending = 12;
	}

	private static void prepareCamera(Minecraft mc, CameraType camera) {
		mc.gui.setScreen(null);
		if (!mc.gui.hud.isHidden()) {
			mc.gui.hud.toggle();
		}
		mc.options.setCameraType(camera);
	}
}
