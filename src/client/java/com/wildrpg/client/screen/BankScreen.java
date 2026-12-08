package com.wildrpg.client.screen;

import com.google.gson.JsonObject;
import com.wildrpg.client.Gfx;
import com.wildrpg.network.Payloads;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Items;

/** 은행 금고: 지갑·예금 잔액, 입금/출금 10·100·1000·전부. */
public class BankScreen extends RpgScreen {
	private static final int W = 236;
	private static final int H = 168;
	private static final String[] AMOUNTS = {"10", "100", "1000", "all"};

	public BankScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.bank.title"), data, W, H);
	}

	@Override
	public String screenId() {
		return "bank";
	}

	@Override
	protected void buildWidgets() {
		long balance = (long) d(data, "balance");
		row("bank_deposit", top + 104, coins());
		row("bank_withdraw", top + 136, balance);
	}

	private void row(String action, int y, long available) {
		int bw = 46;
		int x = left + 46;
		for (String a : AMOUNTS) {
			Component label = a.equals("all") ? Component.translatable("gui.wildrpg.bank.all") : Component.literal(Gfx.formatCoins(Long.parseLong(a)));
			Button b = Button.builder(label, btn -> ClientPlayNetworking.send(new Payloads.RpgAction(action, a)))
					.pos(x, y).size(bw - 4, 20).build();
			b.active = a.equals("all") ? available > 0 : available >= Long.parseLong(a);
			addRenderableWidget(b);
			x += bw;
		}
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		Gfx.panel(g, left, top, W, H, Gfx.DEEPSLATE, Gfx.BRASS);
		Gfx.panel(g, left + 3, top + 3, W - 6, 16, Gfx.DEEPSLATE_DARK, Gfx.BRASS);
		g.text(font, title, left + 8, top + 7, Gfx.GOLD, true);
		Gfx.panel(g, left + 10, top + 26, W - 20, 64, Gfx.PARCHMENT, 0xFF6B5A3E);
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		long balance = (long) d(data, "balance");
		Gfx.item(g, Gfx.stack("wildrpg:gold_coin", 1), left + 16, top + 31);
		g.text(font, Component.translatable("gui.wildrpg.bank.wallet"), left + 38, top + 35, Gfx.MUTED, false);
		String wallet = Gfx.formatCoins(coins()) + "c";
		g.text(font, wallet, left + W - 18 - font.width(wallet), top + 35, Gfx.GOLD, true);
		Gfx.item(g, new net.minecraft.world.item.ItemStack(Items.GOLD_BLOCK), left + 16, top + 53);
		g.text(font, Component.translatable("gui.wildrpg.bank.balance"), left + 38, top + 57, Gfx.MUTED, false);
		String bal = Gfx.formatCoins(balance) + "c";
		g.text(font, bal, left + W - 18 - font.width(bal), top + 57, Gfx.GOLD, true);
		g.text(font, Component.translatable("gui.wildrpg.bank.next", Gfx.formatCoins((long) d(data, "next"))), left + 16, top + 76, Gfx.GREEN, false);
		g.text(font, Component.translatable("gui.wildrpg.bank.deposit"), left + 12, top + 110, Gfx.TEXT, false);
		g.text(font, Component.translatable("gui.wildrpg.bank.withdraw"), left + 12, top + 142, Gfx.TEXT, false);
		g.text(font, Component.translatable("gui.wildrpg.bank.rule", Gfx.formatCoins((long) d(data, "cap"))), left + 10, top + 92, Gfx.MUTED, false);
	}
}
