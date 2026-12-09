package com.wildrpg.client.screen;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.wildrpg.client.Gfx;
import com.wildrpg.network.Payloads;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

/** 도감: 보스(12종 처치 기록) · 몹(처치 수와 10/50/100 보상) · 수집(탭별 보유 수). */
public class CodexScreen extends RpgScreen {
	private static final int W = 384;
	private static final int H = 240;
	private static final int COL = 184;
	private static final String[] TABS = {"boss", "mob", "collection"};
	/** 보상을 받아 화면이 새로고침돼도 보던 탭 유지. */
	private static String tab = "boss";

	/** 자동 촬영용: 열린 도감의 탭을 바꿈. */
	public static void showTab(String t) {
		tab = t;
		if (net.minecraft.client.Minecraft.getInstance().gui.screen() instanceof CodexScreen s) {
			s.rebuildWidgets();
		}
	}

	public CodexScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.codex.title"), data, W, H);
	}

	@Override
	public String screenId() {
		return "codex";
	}

	@Override
	protected void buildWidgets() {
		int x = left + 8;
		for (String t : TABS) {
			Button b = Button.builder(Component.translatable("gui.wildrpg.codex.tab." + t), btn -> {
				tab = t;
				rebuildWidgets();
			}).pos(x, top + 22).size(70, 18).build();
			b.active = !tab.equals(t);
			addRenderableWidget(b);
			x += 74;
		}
		if (tab.equals("mob")) {
			JsonArray mobs = data.getAsJsonArray("mobs");
			for (int n = 0; n < mobs.size(); n++) {
				JsonObject m = mobs.get(n).getAsJsonObject();
				if (b(m, "claimable")) {
					String id = s(m, "id");
					int[] p = mobCell(n);
					addRenderableWidget(Button.builder(Component.translatable("gui.wildrpg.codex.claim"),
									btn -> ClientPlayNetworking.send(new Payloads.RpgAction("codex_claim", id)))
							.pos(p[0] + 140, p[1] - 2).size(36, 12).build());
				}
			}
		}
	}

	private int[] mobCell(int n) {
		return new int[] {left + 12 + (n % 2) * COL, top + 50 + (n / 2) * 13};
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		Gfx.panel(g, left, top, W, H, Gfx.DEEPSLATE, Gfx.BRASS);
		Gfx.panel(g, left + 3, top + 3, W - 6, 16, Gfx.DEEPSLATE_DARK, Gfx.BRASS);
		g.text(font, title, left + 8, top + 7, Gfx.GOLD, true);
		Gfx.panel(g, left + 6, top + 44, W - 12, H - 62, Gfx.PARCHMENT, 0xFF6B5A3E);
		if (tab.equals("boss")) {
			JsonArray bosses = data.getAsJsonArray("bosses");
			for (int n = 0; n < bosses.size(); n++) {
				JsonObject o = bosses.get(n).getAsJsonObject();
				int x = left + 10 + (n % 2) * COL;
				int y = top + 48 + (n / 2) * 27;
				Gfx.panel(g, x, y, COL - 4, 24, b(o, "done") ? 0xFF2E2A22 : 0xFF1E1C18, b(o, "done") ? Gfx.BRASS : 0xFF4A4236);
			}
		}
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		switch (tab) {
			case "boss" -> bosses(g);
			case "mob" -> mobs(g);
			default -> collection(g);
		}
	}

	private void bosses(GuiGraphicsExtractor g) {
		JsonArray bosses = data.getAsJsonArray("bosses");
		for (int n = 0; n < bosses.size(); n++) {
			JsonObject o = bosses.get(n).getAsJsonObject();
			int x = left + 14 + (n % 2) * COL;
			int y = top + 51 + (n / 2) * 27;
			if (b(o, "done")) {
				g.text(font, Component.translatable("entity.wildrpg." + s(o, "id")), x, y, Gfx.GOLD, false);
				g.text(font, Component.translatable("gui.wildrpg.codex.boss_line", i(o, "kills"),
						s(o, "first").isEmpty() ? "-" : s(o, "first")), x, y + 10, Gfx.TEXT, false);
			} else {
				g.text(font, Component.translatable("gui.wildrpg.codex.unknown"), x, y, Gfx.MUTED, false);
				g.text(font, Component.translatable("gui.wildrpg.codex.not_yet"), x, y + 10, 0xFF6B6256, false);
			}
		}
		g.text(font, Component.translatable("gui.wildrpg.codex.boss_goal", i(data, "cleared")), left + 10, top + H - 14,
				i(data, "cleared") >= 12 ? Gfx.GREEN : Gfx.MUTED, false);
	}

	private void mobs(GuiGraphicsExtractor g) {
		JsonArray mobs = data.getAsJsonArray("mobs");
		for (int n = 0; n < mobs.size(); n++) {
			JsonObject m = mobs.get(n).getAsJsonObject();
			int[] p = mobCell(n);
			int kills = i(m, "kills");
			g.text(font, Component.translatable("entity.minecraft." + s(m, "id")), p[0], p[1], kills > 0 ? Gfx.TEXT : Gfx.MUTED, false);
			g.text(font, Component.literal(String.valueOf(kills)), p[0] + 84, p[1], Gfx.GOLD, false);
			if (!b(m, "claimable")) {
				Component next = i(m, "next") == 0 ? Component.translatable("gui.wildrpg.codex.mob_done")
						: Component.translatable("gui.wildrpg.codex.mob_next", i(m, "next"), i(m, "reward"));
				// 오른쪽 정렬: "100마리 → 250c" 처럼 길어져도 옆 칸을 침범하지 않게
				g.text(font, next, p[0] + COL - 14 - font.width(next), p[1], 0xFF8A8172, false);
			}
		}
		g.text(font, Component.translatable("gui.wildrpg.codex.mob_help"), left + 10, top + H - 14, Gfx.MUTED, false);
	}

	private void collection(GuiGraphicsExtractor g) {
		JsonArray tabs = data.getAsJsonArray("collection");
		long owned = 0;
		long total = 0;
		int n = 0;
		for (JsonElement e : tabs) {
			JsonObject o = e.getAsJsonObject();
			int x = left + 14 + (n % 2) * COL;
			int y = top + 52 + (n / 2) * 30;
			long have = (long) d(o, "owned");
			long all = (long) d(o, "total");
			owned += have;
			total += all;
			g.text(font, Component.translatable("gui.wildrpg.wardrobe.tab." + s(o, "tab")), x, y, Gfx.TEXT, false);
			String count = have + " / " + all;
			g.text(font, count, x + COL - 12 - font.width(count), y, have == all && all > 0 ? Gfx.GREEN : Gfx.GOLD, false);
			int barW = COL - 12;
			g.fill(x, y + 12, x + barW, y + 18, 0xFF1E1C18);
			if (all > 0) {
				g.fill(x, y + 12, x + (int) (barW * have / all), y + 18, have == all ? Gfx.GREEN : Gfx.BRASS);
			}
			n++;
		}
		g.text(font, Component.translatable("gui.wildrpg.codex.total", owned, total), left + 10, top + H - 14, Gfx.GOLD, false);
	}
}
