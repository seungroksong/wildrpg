package com.wildrpg.client.screen;

import com.google.gson.JsonObject;
import com.wildrpg.client.ClientSounds;
import com.wildrpg.client.Gfx;
import com.wildrpg.forge.ForgeService;
import com.wildrpg.network.Payloads;
import com.wildrpg.registry.ModItems;
import com.wildrpg.registry.ModSounds;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/**
 * 대장장이 강화 GUI (기획서 5-3, 5-5). 주 손에 든 무기를 강화합니다.
 * [단조하기] → 0.8초 망치 3타(피치 상승) → 서버 결과 → 성공 금빛 / 실패 회색 연출.
 */
public class ForgeScreen extends RpgScreen {
	private static final int W = 300;
	private static final int H = 196;
	private static final long STRIKE_MS = 800;

	private static boolean useStone;
	private static boolean useLegendary;
	private static boolean useProtection;

	private long animStart = -1;
	private int strikesPlayed;
	private boolean sent;
	private int resultOutcome = -1;
	private long resultTime;

	public ForgeScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.forge.title"), data, W, H);
	}

	@Override
	public String screenId() {
		return "forge";
	}

	public void onResult(int outcome, int newLevel) {
		resultOutcome = outcome;
		resultTime = System.currentTimeMillis();
		animStart = -1;
		sent = false;
	}

	@Override
	public void update(JsonObject json) {
		sent = false;
		super.update(json);
	}

	private boolean busy() {
		return animStart >= 0 || sent;
	}

	@Override
	protected void buildWidgets() {
		int rx = left + 150;
		Button stone = Button.builder(toggleLabel("gui.wildrpg.forge.use_stone", useStone, i(data, "stones")), b -> {
			useStone = !useStone;
			if (useStone) {
				useLegendary = false;
			}
			rebuildWidgets();
		}).pos(rx, top + 104).size(142, 14).build();
		stone.active = i(data, "stones") > 0;
		addRenderableWidget(stone);

		Button legendary = Button.builder(toggleLabel("gui.wildrpg.forge.use_legendary", useLegendary, i(data, "legendary_stones")), b -> {
			useLegendary = !useLegendary;
			if (useLegendary) {
				useStone = false;
			}
			rebuildWidgets();
		}).pos(rx, top + 120).size(142, 14).build();
		legendary.active = i(data, "legendary_stones") > 0;
		addRenderableWidget(legendary);

		Button protect = Button.builder(toggleLabel("gui.wildrpg.forge.use_protection", useProtection, i(data, "protections")), b -> {
			useProtection = !useProtection;
			rebuildWidgets();
		}).pos(rx, top + 136).size(142, 14).build();
		protect.active = i(data, "protections") > 0;
		addRenderableWidget(protect);

		Button forge = Button.builder(Component.translatable("gui.wildrpg.forge.button"), b -> {
			if (busy()) {
				return;
			}
			animStart = System.currentTimeMillis();
			strikesPlayed = 0;
			resultOutcome = -1;
			b.active = false;
		}).pos(rx, top + 156).size(142, 24).build();
		forge.active = b(data, "can_forge") && b(data, "has_next") && coins() >= i(data, "cost") && !busy();
		addRenderableWidget(forge);
	}

	private static Component toggleLabel(String key, boolean on, int count) {
		return Component.literal((on ? "[✔] " : "[  ] ")).append(Component.translatable(key, count));
	}

	private int effectiveSuccess() {
		int success = i(data, "success");
		if (useLegendary && i(data, "legendary_stones") > 0) {
			success += i(data, "legendary_bonus");
		} else if (useStone && i(data, "stones") > 0) {
			success += i(data, "stone_bonus");
		}
		return Math.min(100, success);
	}

	@Override
	public void tick() {
		super.tick();
		if (animStart < 0) {
			return;
		}
		long t = System.currentTimeMillis() - animStart;
		// 망치 3타: 0ms, 266ms, 533ms, 타격마다 피치 상승
		while (strikesPlayed < 3 && t >= strikesPlayed * (STRIKE_MS / 3)) {
			ClientSounds.play(ModSounds.FORGE_STRIKE, 0.9F + strikesPlayed * 0.15F);
			strikesPlayed++;
		}
		if (t >= STRIKE_MS && !sent) {
			sent = true;
			animStart = -1;
			ClientPlayNetworking.send(new Payloads.ForgeAction(useStone, useLegendary, useProtection));
		}
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		// 검은 대장간 + 붉은 화로 테두리
		Gfx.panel(g, left, top, W, H, 0xFF18161A, 0xFF9A3412);
		g.fill(left + 1, top + H - 4, left + W - 1, top + H - 1, 0xFFEA580C);
		g.text(font, title, left + 8, top + 7, 0xFFFDBA74, true);
		String bal = Gfx.formatCoins(coins()) + "c";
		g.text(font, bal, left + W - 8 - font.width(bal), top + 7, Gfx.GOLD, true);

		// 모루 제단
		Gfx.panel(g, left + 10, top + 24, 130, 160, 0xFF242129, 0xFF3F3A46);
		g.fill(left + 30, top + 120, left + 120, top + 132, 0xFF3A3A40);
		g.fill(left + 45, top + 132, left + 105, top + 150, 0xFF2E2E33);
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		long now = System.currentTimeMillis();
		ItemStack held = minecraft != null && minecraft.player != null ? minecraft.player.getMainHandItem() : ItemStack.EMPTY;

		// 장비 (3배 확대, 위아래로 둥실)
		float bob = (float) Math.sin(now / 400.0) * 2F;
		if (animStart >= 0) {
			long t = now - animStart;
			bob = (t % (STRIKE_MS / 3)) < 80 ? 3F : 0F;
		}
		if (!held.isEmpty()) {
			g.pose().pushMatrix();
			g.pose().translate(left + 51, top + 66 + bob);
			g.pose().scale(3F);
			Gfx.item(g, held, 0, 0);
			g.pose().popMatrix();
		} else {
			Gfx.item(g, new ItemStack(ModItems.ENHANCEMENT_STONE), left + 67, top + 80);
		}
		int level = ForgeService.levelOf(held);
		String lv = "+" + level;
		g.text(font, lv, left + 75 - font.width(lv) / 2, top + 32, Gfx.GOLD, true);

		// 결과 연출
		if (resultOutcome >= 0 && now - resultTime < 2000) {
			float t = (now - resultTime) / 2000F;
			int alpha = (int) (255 * (1F - t));
			boolean ok = resultOutcome == ForgeService.SUCCESS;
			int color = (Math.max(16, alpha) << 24) | (ok ? 0xFBBF24 : 0x9CA3AF);
			g.fill(left + 11, top + 25, left + 139, top + 183, (Math.max(0, alpha / 4) << 24) | (ok ? 0xF59E0B : 0x6B7280));
			String key = switch (resultOutcome) {
				case ForgeService.SUCCESS -> "gui.wildrpg.forge.result.success";
				case ForgeService.DROP -> "gui.wildrpg.forge.result.drop";
				case ForgeService.PROTECTED -> "gui.wildrpg.forge.result.protected";
				default -> "gui.wildrpg.forge.result.keep";
			};
			Component txt = Component.translatable(key);
			g.text(font, txt, left + 75 - font.width(txt) / 2, top + 160 - Math.round(10 * t), color, true);
		}

		// 우측 정보 패널
		int rx = left + 150;
		int y = top + 26;
		if (!b(data, "can_forge")) {
			for (String line : Gfx.wrap(font, Component.translatable("gui.wildrpg.forge.need_weapon").getString(), 140)) {
				g.text(font, line, rx, y, Gfx.MUTED, false);
				y += 10;
			}
			return;
		}
		if (!b(data, "has_next")) {
			g.text(font, Component.translatable("gui.wildrpg.forge.max"), rx, y, Gfx.GOLD, true);
			return;
		}
		g.text(font, Component.translatable("gui.wildrpg.forge.next", level, level + 1), rx, y, Gfx.TEXT, true);
		y += 12;
		double now1 = d(data, "attack_now");
		double next1 = d(data, "attack_next");
		g.text(font, Component.translatable("gui.wildrpg.forge.attack",
				String.format("%.1f", now1), String.format("%.1f", next1), String.format("%.1f", next1 - now1)), rx, y, Gfx.GREEN, false);
		y += 14;

		// 성공 / 유지 / 하락 막대
		int success = effectiveSuccess();
		int fail = 100 - success;
		int drop = Math.round(fail * i(data, "drop") / 100F);
		if (useProtection && i(data, "protections") > 0) {
			drop = 0;
		}
		int keep = 100 - success - drop;
		int barW = 142;
		int sx = Math.round(barW * success / 100F);
		int kx = Math.round(barW * keep / 100F);
		g.fill(rx, y, rx + sx, y + 8, 0xFF22C55E);
		g.fill(rx + sx, y, rx + sx + kx, y + 8, 0xFFEAB308);
		g.fill(rx + sx + kx, y, rx + barW, y + 8, 0xFFDC2626);
		y += 11;
		g.text(font, Component.translatable("gui.wildrpg.forge.odds", success, keep, drop), rx, y, Gfx.TEXT, false);
		y += 12;
		long cost = i(data, "cost");
		g.text(font, Component.translatable("gui.wildrpg.forge.cost", Gfx.formatCoins(cost)), rx, y,
				coins() >= cost ? Gfx.GOLD : Gfx.RED, true);
		y += 12;
		if (level + 1 >= 7 && i(data, "drop") > 0) {
			g.text(font, Component.translatable("gui.wildrpg.forge.warning"), rx, y, Gfx.RED, false);
		}
	}
}
