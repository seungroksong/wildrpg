package com.wildrpg.client.hud;

import com.wildrpg.client.Gfx;
import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.data.QuestProgress;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModItems;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/**
 * 좌측 상단 RPG HUD (기획서 5-1).
 * 1행: 레벨 뱃지 + 경험치 바, 2행: 코인 잔액(롤링 + 증감 팝업), 3행: 의뢰 트래커(O 키로 접기).
 */
public final class RpgHud {
	public static boolean trackerVisible = true;

	private static final int X = 10;
	private static final int Y = 10;
	private static final int WIDTH = 140;
	private static final long ROLL_MS = 350;
	private static final long POPUP_MS = 1200;

	private static long shownCoins = -1;
	private static long rollFrom;
	private static long rollTo;
	private static long rollStart;
	private static long popupDelta;
	private static long popupStart;

	private static ItemStack coinIcon;

	private RpgHud() {
	}

	public static void extract(GuiGraphicsExtractor g, DeltaTracker delta) {
		Minecraft mc = Minecraft.getInstance();
		if (mc.player == null || mc.gui.hud.isHidden() || mc.gui.screen() instanceof ChatScreen) {
			return;
		}
		PlayerRpgData data = mc.player.getAttached(ModAttachments.RPG);
		if (data == null) {
			data = PlayerRpgData.EMPTY;
		}
		Font font = mc.font;
		long now = System.currentTimeMillis();
		updateCoins(data.coins(), now);

		g.pose().pushMatrix();
		boolean compact = g.guiWidth() < 360;
		if (compact) {
			g.pose().translate(X, Y);
			g.pose().scale(0.85F);
			g.pose().translate(-X, -Y);
		}

		// 1행: 프로필 카드
		int y = Y;
		Gfx.panel(g, X, y, WIDTH, 28, 0xC0201E24, 0xFF4A4650);
		Gfx.panel(g, X + 3, y + 3, 22, 22, Gfx.DEEPSLATE_DARK, Gfx.BRASS);
		String lv = String.valueOf(data.adventureLevel());
		g.text(font, lv, X + 14 - font.width(lv) / 2, y + 10, Gfx.GOLD, true);
		g.text(font, Component.translatable("hud.wildrpg.level", data.adventureLevel()), X + 30, y + 4, Gfx.TEXT, true);
		Component title = titleFor(data.adventureLevel());
		g.text(font, title, X + 30 + font.width(Component.translatable("hud.wildrpg.level", data.adventureLevel())) + 6, y + 4, Gfx.MUTED, true);
		int need = PlayerRpgData.xpToNext(data.adventureLevel());
		float ratio = data.adventureLevel() >= PlayerRpgData.MAX_LEVEL ? 1F : Math.min(1F, data.adventureXp() / (float) need);
		int barX = X + 30;
		int barY = y + 17;
		int barW = 90;
		g.fill(barX, barY, barX + barW, barY + 6, 0xFF15141A);
		int fillW = Math.round(barW * ratio);
		if (fillW > 0) {
			g.fillGradient(barX, barY, barX + fillW, barY + 6, 0xFF2DD4BF, 0xFFFBBF24);
		}
		String pct = Math.round(ratio * 100) + "%";
		g.text(font, pct, barX + barW + 3, barY - 1, Gfx.MUTED, true);

		// 2행: 코인
		y += 30;
		Gfx.panel(g, X, y, WIDTH, 18, 0xA0101014, 0xFF3A3640);
		if (coinIcon == null) {
			coinIcon = new ItemStack(ModItems.GOLD_COIN);
		}
		g.pose().pushMatrix();
		g.pose().translate(X + 3, y + 2);
		g.pose().scale(0.875F);
		Gfx.item(g, coinIcon, 0, 0);
		g.pose().popMatrix();
		g.text(font, Gfx.formatCoins(shownCoins), X + 22, y + 5, Gfx.GOLD, true);
		if (popupDelta != 0 && now - popupStart < POPUP_MS) {
			float t = (now - popupStart) / (float) POPUP_MS;
			int alpha = Math.max(16, (int) (255 * (1F - t)));
			int color = (alpha << 24) | (popupDelta > 0 ? 0xFFD34D : 0xF87171);
			String txt = (popupDelta > 0 ? "+" : "") + Gfx.formatCoins(popupDelta);
			g.text(font, txt, X + 26 + font.width(Gfx.formatCoins(shownCoins)), y + 5 - Math.round(8 * t), color, true);
		}

		// 3행: 의뢰 트래커
		y += 20;
		if (trackerVisible && !data.dailyQuests().isEmpty()) {
			int rows = 0;
			for (QuestProgress q : data.dailyQuests()) {
				if (!q.claimed()) {
					rows++;
				}
			}
			if (rows == 0) {
				Gfx.panel(g, X, y, WIDTH, 14, 0x90101014, 0xFF2F2C36);
				g.text(font, Component.translatable("hud.wildrpg.quests_done"), X + 4, y + 3, Gfx.GREEN, true);
			} else {
				int shown = 0;
				for (QuestProgress q : data.dailyQuests()) {
					if (q.claimed() || shown >= 2) {
						continue;
					}
					Gfx.panel(g, X, y, WIDTH, 14, 0x90101014, 0xFF2F2C36);
					String count = q.progress() + " / " + q.required();
					int countW = font.width(count);
					String name = Component.translatable(q.titleKey()).getString();
					while (font.width(name) > WIDTH - countW - 14 && name.length() > 1) {
						name = name.substring(0, name.length() - 1);
					}
					g.text(font, name, X + 4, y + 3, q.isDone() ? Gfx.GREEN : Gfx.TEXT, true);
					g.text(font, count, X + WIDTH - countW - 4, y + 3, q.isDone() ? Gfx.GREEN : Gfx.MUTED, true);
					y += 15;
					shown++;
				}
			}
		}
		g.pose().popMatrix();
	}

	private static Component titleFor(int level) {
		if (level >= 30) {
			return Component.translatable("title.wildrpg.legend");
		}
		if (level >= 20) {
			return Component.translatable("title.wildrpg.veteran");
		}
		if (level >= 10) {
			return Component.translatable("title.wildrpg.novice");
		}
		return Component.empty();
	}

	private static void updateCoins(long target, long now) {
		if (shownCoins < 0) {
			shownCoins = target;
			rollTo = target;
			return;
		}
		if (target != rollTo) {
			popupDelta = target - rollTo;
			popupStart = now;
			rollFrom = shownCoins;
			rollTo = target;
			rollStart = now;
		}
		if (shownCoins != rollTo) {
			float t = Math.min(1F, (now - rollStart) / (float) ROLL_MS);
			shownCoins = rollFrom + Math.round((rollTo - rollFrom) * t);
		}
	}
}
