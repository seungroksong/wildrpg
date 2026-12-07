package com.wildrpg.client.screen;

import com.google.gson.JsonObject;
import com.wildrpg.client.Gfx;
import com.wildrpg.network.Payloads;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

/** 감정사 (기획서 7-2). 주 손에 든 장비의 감정 능력치를 100코인에 새로 뽑습니다. */
public class AppraiserScreen extends RpgScreen {
	private static final int W = 220;
	private static final int H = 130;

	public AppraiserScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.appraiser.title"), data, W, H);
	}

	@Override
	public String screenId() {
		return "appraiser";
	}

	@Override
	protected void buildWidgets() {
		Button go = Button.builder(Component.translatable("gui.wildrpg.appraiser.button", i(data, "cost")),
						b -> ClientPlayNetworking.send(new Payloads.RpgAction("appraise", "")))
				.pos(left + 40, top + H - 30).size(W - 80, 20).build();
		go.active = b(data, "can") && coins() >= i(data, "cost");
		addRenderableWidget(go);
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		Gfx.panel(g, left, top, W, H, 0xFF1F2A2E, 0xFF3E6B73);
		g.text(font, title, left + 8, top + 7, Gfx.GOLD, true);
		String bal = Gfx.formatCoins(coins()) + "c";
		g.text(font, bal, left + W - 8 - font.width(bal), top + 7, Gfx.GOLD, true);
		Gfx.panel(g, left + 10, top + 24, 24, 24, 0xFF15201F, 0xFF3E6B73);
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		Gfx.item(g, Gfx.stack(s(data, "item"), 1), left + 14, top + 28);
		if (!b(data, "can")) {
			g.text(font, Component.translatable("gui.wildrpg.appraiser.hold"), left + 42, top + 32, Gfx.RED, false);
			return;
		}
		String cur = s(data, "current");
		if (cur.isEmpty()) {
			g.text(font, Component.translatable("gui.wildrpg.appraiser.none"), left + 42, top + 32, Gfx.MUTED, false);
		} else {
			String[] parts = cur.split("\\|");
			if (parts.length == 3) {
				g.text(font, Component.translatable("appraisal.wildrpg." + parts[0]).append(" +" + parts[1]), left + 42, top + 26, Gfx.TEXT, false);
				g.text(font, Component.translatable("rarity.wildrpg." + parts[2]), left + 42, top + 38, Gfx.rarityColor(parts[2]), false);
			}
		}
		g.text(font, Component.translatable("gui.wildrpg.appraiser.odds"), left + 10, top + 60, Gfx.MUTED, false);
	}
}
