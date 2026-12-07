package com.wildrpg.client.screen;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.wildrpg.client.ClientSounds;
import com.wildrpg.client.Gfx;
import com.wildrpg.network.Payloads;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.network.chat.Component;

/**
 * 상점 GUI (기획서 5-2). 좌측 탭 + 4x3 상품 카드 + 우측 상세/구매 패널 + 하단 잔액.
 * 마지막 탭 "판매함"에서 잡템을 묶음 단위로 팝니다 (Shift 없이 "전부" 버튼).
 */
public class ShopScreen extends RpgScreen {
	private static final int W = 340;
	private static final int H = 212;
	private static final int COLS = 4;
	private static final int ROWS = 3;
	private static final int CARD_W = 40;
	private static final int CARD_H = 44;
	private static final String SELL_TAB = "sell";

	private static String tab = "deals";
	private static String selectedId = "";
	private int page;
	private int quantity = 1;

	private final List<CardPos> cards = new ArrayList<>();
	private final List<SellRow> sellRows = new ArrayList<>();

	private record CardPos(JsonObject item, int x, int y) {
	}

	private record SellRow(JsonObject rate, int x, int y) {
	}

	public ShopScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.shop.title"), data, W, H);
	}

	@Override
	public String screenId() {
		return "shop";
	}

	private List<String> tabs() {
		List<String> list = new ArrayList<>();
		for (JsonElement e : data.getAsJsonArray("categories")) {
			list.add(e.getAsString());
		}
		list.add(SELL_TAB);
		return list;
	}

	private List<JsonObject> itemsOfTab() {
		List<JsonObject> list = new ArrayList<>();
		String deal = s(data, "deal");
		for (JsonElement e : data.getAsJsonArray("items")) {
			JsonObject o = e.getAsJsonObject();
			boolean show = tab.equals("deals") ? b(o, "deal_eligible") : s(o, "category").equals(tab);
			if (show) {
				if (s(o, "id").equals(deal)) {
					list.addFirst(o);
				} else {
					list.add(o);
				}
			}
		}
		return list;
	}

	private JsonObject selected() {
		for (JsonElement e : data.getAsJsonArray("items")) {
			if (s(e.getAsJsonObject(), "id").equals(selectedId)) {
				return e.getAsJsonObject();
			}
		}
		return null;
	}

	@Override
	protected void buildWidgets() {
		cards.clear();
		sellRows.clear();

		// 좌측 탭
		List<String> tabs = tabs();
		for (int t = 0; t < tabs.size(); t++) {
			String id = tabs.get(t);
			Component label = Component.translatable(id.equals(SELL_TAB) ? "gui.wildrpg.shop.quick_sell" : "gui.wildrpg.shop.tab." + id);
			Button button = Button.builder(label, b -> {
				tab = id;
				page = 0;
				ClientSounds.tabSwitch();
				rebuildWidgets();
			}).pos(left + 6, top + 22 + t * 26).size(64, 22).build();
			button.active = !id.equals(tab);
			addRenderableWidget(button);
		}

		if (tab.equals(SELL_TAB)) {
			buildSellRows();
		} else {
			buildCards();
		}
		buildDetail();
	}

	private void buildCards() {
		List<JsonObject> items = itemsOfTab();
		int perPage = COLS * ROWS;
		int pages = Math.max(1, (items.size() + perPage - 1) / perPage);
		page = Math.min(page, pages - 1);
		for (int n = 0; n < perPage; n++) {
			int index = page * perPage + n;
			if (index >= items.size()) {
				break;
			}
			JsonObject item = items.get(index);
			int x = left + 76 + (n % COLS) * (CARD_W + 2);
			int y = top + 22 + (n / COLS) * (CARD_H + 2);
			Button card = Button.builder(Component.empty(), b -> {
				if (b(item, "locked")) {
					ClientSounds.deny();
				}
				selectedId = s(item, "id");
				quantity = 1;
				rebuildWidgets();
			}).pos(x, y).size(CARD_W, CARD_H).tooltip(Tooltip.create(tooltipFor(item))).build();
			addRenderableWidget(card);
			cards.add(new CardPos(item, x, y));
		}
		if (pages > 1) {
			addRenderableWidget(Button.builder(Component.literal("<"), b -> {
				page = Math.max(0, page - 1);
				rebuildWidgets();
			}).pos(left + 76, top + H - 20).size(16, 14).build());
			addRenderableWidget(Button.builder(Component.literal(">"), b -> {
				page = Math.min(pages - 1, page + 1);
				rebuildWidgets();
			}).pos(left + 76 + 4 * (CARD_W + 2) - 18, top + H - 20).size(16, 14).build());
		}
	}

	private Component tooltipFor(JsonObject item) {
		Component name = Component.translatable(s(item, "name_key"));
		if (b(item, "locked")) {
			return Component.empty().append(name).append("\n").append(Component.literal(s(item, "lock_reason")));
		}
		return name;
	}

	private void buildSellRows() {
		int n = 0;
		for (JsonElement e : data.getAsJsonArray("sell")) {
			JsonObject rate = e.getAsJsonObject();
			int x = left + 76;
			int y = top + 22 + n * 18;
			String itemId = s(rate, "item");
			Button one = Button.builder(Component.translatable("gui.wildrpg.shop.sell_one"), b ->
					ClientPlayNetworking.send(new Payloads.ShopSell(itemId, false))).pos(x + 108, y).size(28, 16).build();
			Button all = Button.builder(Component.translatable("gui.wildrpg.shop.sell_all"), b ->
					ClientPlayNetworking.send(new Payloads.ShopSell(itemId, true))).pos(x + 138, y).size(28, 16).build();
			boolean can = i(rate, "have") >= i(rate, "unit");
			one.active = can;
			all.active = can;
			addRenderableWidget(one);
			addRenderableWidget(all);
			sellRows.add(new SellRow(rate, x, y));
			n++;
			if (n >= 9) {
				break;
			}
		}
	}

	private void buildDetail() {
		JsonObject item = selected();
		if (item == null || tab.equals(SELL_TAB)) {
			return;
		}
		int dx = left + 248;
		int qy = top + 140;
		int max = Math.max(1, i(item, "max"));
		String[] labels = {"-1", "+1", "+16", "MAX"};
		int[] deltas = {-1, 1, 16, Integer.MAX_VALUE};
		for (int k = 0; k < 4; k++) {
			int delta = deltas[k];
			Button q = Button.builder(Component.literal(labels[k]), b -> {
				if (delta == Integer.MAX_VALUE) {
					int price = Math.max(1, i(item, "final_price"));
					quantity = (int) Math.max(1, Math.min(max, coins() / price));
				} else {
					quantity = Math.max(1, Math.min(max, quantity + delta));
				}
				rebuildWidgets();
			}).pos(dx + k * 21, qy).size(20, 14).build();
			q.active = max > 1;
			addRenderableWidget(q);
		}
		long total = (long) i(item, "final_price") * quantity;
		Button buy = Button.builder(Component.translatable("gui.wildrpg.shop.buy"), b -> {
			ClientPlayNetworking.send(new Payloads.ShopBuy(s(item, "id"), quantity));
		}).pos(dx, top + 172).size(84, 18).build();
		buy.active = !b(item, "locked") && coins() >= total;
		addRenderableWidget(buy);
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		// 본체: 양피지·목재·황동 느낌의 색 판
		Gfx.panel(g, left, top, W, H, Gfx.PARCHMENT, Gfx.BRASS);
		g.text(font, title, left + 8, top + 7, Gfx.GOLD, true);
		// 상세 패널 바탕
		Gfx.panel(g, left + 244, top + 20, 92, 172, 0xFF2A231B, 0xFF5A4630);
		// 하단 상태 바
		g.fill(left + 1, top + H - 16, left + W - 1, top + H - 1, 0xFF241D16);
		g.text(font, Component.translatable("gui.wildrpg.shop.balance", Gfx.formatCoins(coins())), left + 8, top + H - 12, Gfx.GOLD, true);
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		String deal = s(data, "deal");
		int discount = i(data, "discount");
		for (CardPos card : cards) {
			JsonObject item = card.item();
			int x = card.x();
			int y = card.y();
			g.fill(x + 1, y + 1, x + CARD_W - 1, y + 3, Gfx.rarityColor(s(item, "rarity")));
			Gfx.item(g, Gfx.stack(s(item, "icon"), i(item, "count")), x + 12, y + 6);
			String price = Gfx.formatCoins(i(item, "final_price"));
			g.text(font, price, x + (CARD_W - font.width(price)) / 2, y + 30, Gfx.GOLD, true);
			if (s(item, "id").equals(deal)) {
				g.fill(x + CARD_W - 22, y + 3, x + CARD_W - 1, y + 12, 0xFFB91C1C);
				g.text(font, "-" + discount + "%", x + CARD_W - 21, y + 4, 0xFFFFFFFF, false);
			}
			if (b(item, "locked")) {
				g.fill(x + 1, y + 1, x + CARD_W - 1, y + CARD_H - 1, 0xA0000000);
				Component lock = Component.translatable("gui.wildrpg.shop.locked_short");
				g.text(font, lock, x + (CARD_W - font.width(lock)) / 2, y + 18, Gfx.MUTED, true);
			}
			if (s(item, "id").equals(selectedId)) {
				g.outline(x, y, CARD_W, CARD_H, Gfx.GOLD);
			}
		}

		for (SellRow row : sellRows) {
			JsonObject rate = row.rate();
			Gfx.item(g, Gfx.stack(s(rate, "item"), 1), row.x(), row.y());
			String txt = i(rate, "unit") + " → " + i(rate, "coins") + "c";
			g.text(font, txt, row.x() + 20, row.y() + 4, Gfx.TEXT, true);
			String have = "(" + i(rate, "have") + ")";
			g.text(font, have, row.x() + 70, row.y() + 4, Gfx.MUTED, true);
		}

		extractDetail(g);
	}

	private void extractDetail(GuiGraphicsExtractor g) {
		int dx = left + 248;
		int dy = top + 24;
		if (tab.equals(SELL_TAB)) {
			for (String line : Gfx.wrap(font, Component.translatable("gui.wildrpg.shop.sell_help").getString(), 84)) {
				g.text(font, line, dx, dy, Gfx.MUTED, false);
				dy += 10;
			}
			return;
		}
		JsonObject item = selected();
		if (item == null) {
			for (String line : Gfx.wrap(font, Component.translatable("gui.wildrpg.shop.pick").getString(), 84)) {
				g.text(font, line, dx, dy, Gfx.MUTED, false);
				dy += 10;
			}
			return;
		}
		// 32x32 확대 아이콘
		g.pose().pushMatrix();
		g.pose().translate(dx + 26, dy);
		g.pose().scale(2F);
		Gfx.item(g, Gfx.stack(s(item, "icon"), i(item, "count")), 0, 0);
		g.pose().popMatrix();
		dy += 36;
		int color = Gfx.rarityColor(s(item, "rarity"));
		for (String line : Gfx.wrap(font, Component.translatable(s(item, "name_key")).getString(), 84)) {
			g.text(font, line, dx, dy, color, true);
			dy += 10;
		}
		g.text(font, Component.translatable("rarity.wildrpg." + s(item, "rarity")), dx, dy, color, false);
		dy += 11;
		String descKey = s(item, "desc_key");
		if (!descKey.isEmpty()) {
			List<String> lines = Gfx.wrap(font, Component.translatable(descKey).getString(), 84);
			for (int n = 0; n < Math.min(3, lines.size()); n++) {
				g.text(font, lines.get(n), dx, dy, Gfx.MUTED, false);
				dy += 9;
			}
		}
		if (b(item, "locked")) {
			for (String line : Gfx.wrap(font, s(item, "lock_reason"), 84)) {
				g.text(font, line, dx, top + 128 - 10, Gfx.RED, false);
			}
		}
		long total = (long) i(item, "final_price") * quantity;
		String qty = "x" + quantity + "  = " + Gfx.formatCoins(total) + "c";
		g.text(font, qty, dx, top + 158, coins() >= total ? Gfx.GOLD : Gfx.RED, true);
		if (i(item, "final_price") != i(item, "price")) {
			String old = Gfx.formatCoins(i(item, "price"));
			int w = font.width(old);
			g.text(font, old, dx + 84 - w, top + 128, Gfx.MUTED, false);
			g.fill(dx + 84 - w, top + 132, dx + 84, top + 133, Gfx.RED);
		}
	}
}
