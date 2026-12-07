package com.wildrpg.client.screen;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.wildrpg.client.Gfx;
import com.wildrpg.network.Payloads;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

/** 매일 의뢰 게시판 (기획서 6절). 3개 의뢰, 보상 받기 / 다시 뽑기, 올클리어 보너스. */
public class QuestScreen extends RpgScreen {
	private static final int W = 300;
	private static final int H = 206;
	private static final int ROW_H = 52;

	public QuestScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.quests.title"), data, W, H);
	}

	@Override
	public String screenId() {
		return "quests";
	}

	private List<JsonObject> quests() {
		List<JsonObject> list = new ArrayList<>();
		for (JsonElement e : data.getAsJsonArray("quests")) {
			list.add(e.getAsJsonObject());
		}
		return list;
	}

	@Override
	protected void buildWidgets() {
		List<JsonObject> quests = quests();
		for (int slot = 0; slot < quests.size(); slot++) {
			JsonObject q = quests.get(slot);
			int y = top + 22 + slot * ROW_H;
			final int s = slot;
			boolean claimed = b(q, "claimed");
			boolean deliver = "deliver_item".equals(s(q, "type"));
			boolean ready = deliver ? i(q, "have") >= i(q, "required") : i(q, "progress") >= i(q, "required");
			Component label = Component.translatable(claimed ? "gui.wildrpg.quests.claimed"
					: deliver ? "gui.wildrpg.quests.deliver" : "gui.wildrpg.quests.claim");
			Button claim = Button.builder(label, b -> ClientPlayNetworking.send(new Payloads.QuestAction("claim", s)))
					.pos(left + W - 70, y + 6).size(62, 18).build();
			claim.active = !claimed && ready;
			addRenderableWidget(claim);

			Button reroll = Button.builder(Component.translatable("gui.wildrpg.quests.reroll", i(data, "reroll_cost")),
					b -> ClientPlayNetworking.send(new Payloads.QuestAction("reroll", s)))
					.pos(left + W - 70, y + 27).size(62, 16).build();
			reroll.active = !claimed && coins() >= i(data, "reroll_cost");
			addRenderableWidget(reroll);
		}
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		Gfx.panel(g, left, top, W, H, 0xFF2B2219, 0xFF6B4F2E);
		g.text(font, title, left + 8, top + 7, Gfx.GOLD, true);
		String bal = Gfx.formatCoins(coins()) + "c";
		g.text(font, bal, left + W - 8 - font.width(bal), top + 7, Gfx.GOLD, true);

		List<JsonObject> quests = quests();
		for (int slot = 0; slot < quests.size(); slot++) {
			JsonObject q = quests.get(slot);
			int x = left + 6;
			int y = top + 20 + slot * ROW_H;
			boolean claimed = b(q, "claimed");
			Gfx.panel(g, x, y, W - 12, ROW_H - 4, claimed ? 0xFF22301F : 0xFF3A2F22, 0xFF5A4630);
		}
		if (quests.isEmpty()) {
			g.text(font, Component.translatable("gui.wildrpg.quests.none"), left + 10, top + 30, Gfx.MUTED, false);
		}

		int by = top + H - 22;
		g.fill(left + 1, by, left + W - 1, top + H - 1, 0xFF201911);
		Component bonus = b(data, "all_clear_claimed")
				? Component.translatable("gui.wildrpg.quests.all_clear_done")
				: Component.translatable("gui.wildrpg.quests.all_clear", i(data, "all_clear_coins"), i(data, "all_clear_xp"));
		g.text(font, bonus, left + 8, by + 7, b(data, "all_clear_claimed") ? Gfx.GREEN : Gfx.YELLOW, true);
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		List<JsonObject> quests = quests();
		for (int slot = 0; slot < quests.size(); slot++) {
			JsonObject q = quests.get(slot);
			int x = left + 10;
			int y = top + 24 + slot * ROW_H;
			Gfx.item(g, Gfx.stack(s(q, "icon"), 1), x, y + 2);
			int tx = x + 22;
			int textW = W - 112;
			g.text(font, Component.translatable(s(q, "title_key")), tx, y, b(q, "claimed") ? Gfx.MUTED : Gfx.TEXT, true);
			String desc = Component.translatable(s(q, "desc_key")).getString();
			List<String> lines = Gfx.wrap(font, desc, textW);
			if (!lines.isEmpty()) {
				g.text(font, lines.getFirst(), tx, y + 11, Gfx.MUTED, false);
			}
			// 진행도 바
			boolean deliver = "deliver_item".equals(s(q, "type"));
			int progress = deliver ? Math.min(i(q, "have"), i(q, "required")) : i(q, "progress");
			int required = Math.max(1, i(q, "required"));
			int barW = textW - 50;
			g.fill(tx, y + 24, tx + barW, y + 29, 0xFF15120E);
			int fw = Math.round(barW * Math.min(1F, progress / (float) required));
			if (fw > 0) {
				g.fill(tx, y + 24, tx + fw, y + 29, progress >= required ? 0xFF4ADE80 : 0xFF2DD4BF);
			}
			g.text(font, progress + "/" + required, tx + barW + 4, y + 22, Gfx.TEXT, false);
			Component reward = Component.translatable("gui.wildrpg.quests.reward", i(q, "reward_coins"), i(q, "reward_xp"));
			g.text(font, reward, tx, y + 33, Gfx.GOLD, false);
		}
	}
}
