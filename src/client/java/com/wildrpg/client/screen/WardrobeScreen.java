package com.wildrpg.client.screen;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.wildrpg.client.ClientSounds;
import com.wildrpg.client.Gfx;
import com.wildrpg.network.Payloads;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

/** 꾸미기 옷장 + 꾸미기 상점 + 마구간 (기획서 11·12절). U 키. 왼쪽 칸 탭, 오른쪽 2열×5줄 카드. */
public class WardrobeScreen extends RpgScreen {
	private static final String[] TABS = {"mount", "pet", "head", "face", "back", "waist", "aura", "foot", "weapon", "title"};
	private static final int W = 372;
	private static final int H = 226;
	private static final int TAB_W = 76;
	private static final int CARD_W = 140;
	private static final int CARD_H = 34;
	private static final int PER_PAGE = 10;
	private static String tab = "mount";
	private static int page;

	public WardrobeScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.wardrobe.title"), data, W, H);
	}

	@Override
	public String screenId() {
		return "wardrobe";
	}

	private List<JsonObject> entries() {
		List<JsonObject> list = new ArrayList<>();
		for (JsonElement e : data.getAsJsonArray("entries")) {
			JsonObject o = e.getAsJsonObject();
			if (tab.equals(s(o, "tab"))) {
				list.add(o);
			}
		}
		return list;
	}

	private int pages() {
		return Math.max(1, (entries().size() + PER_PAGE - 1) / PER_PAGE);
	}

	private int cardX(int n) {
		return left + TAB_W + 14 + (n % 2) * (CARD_W + 6);
	}

	private int cardY(int n) {
		return top + 22 + (n / 2) * (CARD_H + 4);
	}

	@Override
	protected void buildWidgets() {
		for (int t = 0; t < TABS.length; t++) {
			String id = TABS[t];
			Button b = Button.builder(Component.translatable("gui.wildrpg.wardrobe.tab." + id), x -> {
				tab = id;
				page = 0;
				ClientSounds.tabSwitch();
				rebuildWidgets();
			}).pos(left + 6, top + 20 + t * 19).size(TAB_W, 17).build();
			b.active = !id.equals(tab);
			addRenderableWidget(b);
		}
		page = Math.min(page, pages() - 1);
		List<JsonObject> list = entries();
		for (int n = 0; n < PER_PAGE; n++) {
			int idx = page * PER_PAGE + n;
			if (idx >= list.size()) {
				break;
			}
			JsonObject o = list.get(idx);
			String id = s(o, "id");
			boolean owned = b(o, "owned");
			boolean equipped = b(o, "equipped");
			Component label;
			Payloads.RpgAction action;
			boolean closeAfter = false;
			if (!owned) {
				label = Component.translatable("gui.wildrpg.wardrobe.buy");
				action = new Payloads.RpgAction("cos_buy", id);
			} else if (tab.equals("mount")) {
				label = Component.translatable(equipped ? "gui.wildrpg.wardrobe.dismiss" : "gui.wildrpg.wardrobe.ride");
				action = equipped ? new Payloads.RpgAction("cos_unequip", "mount") : new Payloads.RpgAction("cos_equip", id);
				closeAfter = !equipped;
			} else if (equipped) {
				label = Component.translatable("gui.wildrpg.wardrobe.unequip");
				action = new Payloads.RpgAction("cos_unequip", tab);
			} else {
				label = Component.translatable(tab.equals("pet") ? "gui.wildrpg.wardrobe.call" : "gui.wildrpg.wardrobe.equip");
				action = new Payloads.RpgAction("cos_equip", id);
			}
			boolean close = closeAfter;
			Button btn = Button.builder(label, x -> {
				ClientPlayNetworking.send(action);
				if (close) {
					onClose();
				}
			}).pos(cardX(n) + CARD_W - 44, cardY(n) + 15).size(40, 15).build();
			btn.active = owned || (!o.has("lock") && coins() >= i(o, "price"));
			addRenderableWidget(btn);
		}
		Button prev = Button.builder(Component.literal("<"), x -> {
			page--;
			rebuildWidgets();
		}).pos(left + W - 60, top + H - 18).size(16, 14).build();
		prev.active = page > 0;
		addRenderableWidget(prev);
		Button next = Button.builder(Component.literal(">"), x -> {
			page++;
			rebuildWidgets();
		}).pos(left + W - 22, top + H - 18).size(16, 14).build();
		next.active = page < pages() - 1;
		addRenderableWidget(next);
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		// 벨벳 옷장 느낌: 짙은 자주 판 + 황동 테두리
		Gfx.panel(g, left, top, W, H, 0xFF2A1830, Gfx.BRASS);
		g.fill(left + TAB_W + 10, top + 18, left + TAB_W + 11, top + H - 22, 0xFF5B3A5E);
		g.text(font, title, left + 8, top + 6, Gfx.GOLD, true);
		List<JsonObject> list = entries();
		for (int n = 0; n < PER_PAGE; n++) {
			int idx = page * PER_PAGE + n;
			if (idx >= list.size()) {
				break;
			}
			JsonObject o = list.get(idx);
			int x = cardX(n);
			int y = cardY(n);
			int border = b(o, "equipped") ? Gfx.GREEN : b(o, "featured") ? Gfx.YELLOW : Gfx.rarityColor(s(o, "rarity"));
			Gfx.panel(g, x, y, CARD_W, CARD_H, b(o, "owned") ? 0xFF3A2440 : 0xFF221526, border);
			int color = i(o, "color");
			if (color != 0) {
				g.fill(x + 4, y + 4, x + 10, y + 10, 0xFF000000 | color);
			}
		}
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		List<JsonObject> list = entries();
		for (int n = 0; n < PER_PAGE; n++) {
			int idx = page * PER_PAGE + n;
			if (idx >= list.size()) {
				break;
			}
			JsonObject o = list.get(idx);
			int x = cardX(n);
			int y = cardY(n);
			String id = s(o, "id");
			Component name = Component.translatable("collect.wildrpg." + id);
			List<String> nameLines = Gfx.wrap(font, name.getString(), CARD_W - 18);
			g.text(font, nameLines.isEmpty() ? "" : nameLines.getFirst(), x + 13, y + 3, Gfx.rarityColor(s(o, "rarity")), true);
			Component status;
			int statusColor;
			if (b(o, "equipped")) {
				status = Component.translatable("gui.wildrpg.wardrobe.equipped");
				statusColor = Gfx.GREEN;
			} else if (b(o, "owned")) {
				status = Component.translatable("gui.wildrpg.wardrobe.owned");
				statusColor = Gfx.MUTED;
			} else if (o.has("lock")) {
				status = Component.translatable("gui.wildrpg.wardrobe.locked");
				statusColor = Gfx.RED;
			} else {
				status = Component.translatable("gui.wildrpg.wardrobe.price", i(o, "price"));
				statusColor = b(o, "featured") ? Gfx.YELLOW : Gfx.GOLD;
			}
			g.text(font, status, x + 4, y + 19, statusColor, false);

			if (mouseX >= x && mouseX < x + CARD_W - 46 && mouseY >= y && mouseY < y + CARD_H) {
				List<FormattedCharSequence> tip = new ArrayList<>();
				tip.add(name.copy().withColor(Gfx.rarityColor(s(o, "rarity"))).getVisualOrderText());
				tip.add(Component.translatable("rarity.wildrpg." + s(o, "rarity")).withStyle(ChatFormatting.GRAY).getVisualOrderText());
				for (String line : Gfx.wrap(font, Component.translatable("collect.wildrpg." + id + ".desc").getString(), 180)) {
					tip.add(Component.literal(line).getVisualOrderText());
				}
				if (b(o, "featured")) {
					tip.add(Component.translatable("gui.wildrpg.wardrobe.featured", i(o, "base_price")).withStyle(ChatFormatting.YELLOW).getVisualOrderText());
				}
				if (o.has("lock") && !b(o, "owned")) {
					Component why = o.has("boss")
							? Component.translatable(s(o, "lock"), Component.translatable("entity.wildrpg." + s(o, "boss")))
							: Component.translatable(s(o, "lock"));
					tip.add(why.copy().withStyle(ChatFormatting.RED).getVisualOrderText());
				}
				g.setTooltipForNextFrame(tip, mouseX, mouseY);
			}
		}
		String pg = (page + 1) + " / " + pages();
		g.text(font, pg, left + W - 41 - font.width(pg) / 2 + 2, top + H - 15, Gfx.TEXT, false);
		g.text(font, Component.translatable("gui.wildrpg.shop.balance", Gfx.formatCoins(coins())), left + 8, top + H - 14, Gfx.GOLD, true);
		Component hint = Component.translatable("gui.wildrpg.wardrobe.hint");
		g.text(font, hint, left + TAB_W + 14, top + H - 14, Gfx.MUTED, false);
	}
}
