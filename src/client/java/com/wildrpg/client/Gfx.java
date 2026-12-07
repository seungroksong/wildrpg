package com.wildrpg.client;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * 그리기 도우미. 지금은 텍스처 없이 색 상자로 그립니다.
 * 아트(gui/*.png)가 나오면 panel() 등을 blit 으로 바꾸면 됩니다.
 */
public final class Gfx {
	// 등급 색 (기획서 5-4)
	public static final int COMMON = 0xFFCBD5E1;
	public static final int RARE = 0xFF38BDF8;
	public static final int EPIC = 0xFFC084FC;
	public static final int LEGENDARY = 0xFFFBBF24;

	public static final int DEEPSLATE = 0xFF2B2B33;
	public static final int DEEPSLATE_DARK = 0xFF1A1A20;
	public static final int BRASS = 0xFFB08D57;
	public static final int PARCHMENT = 0xFF3B3126;
	public static final int TEXT = 0xFFF1E9DA;
	public static final int MUTED = 0xFF9A9284;
	public static final int GOLD = 0xFFFFD34D;
	public static final int GREEN = 0xFF6EE7A0;
	public static final int RED = 0xFFF87171;
	public static final int YELLOW = 0xFFFACC15;

	private Gfx() {
	}

	public static int rarityColor(String rarity) {
		return switch (rarity) {
			case "rare" -> RARE;
			case "epic" -> EPIC;
			case "legendary" -> LEGENDARY;
			default -> COMMON;
		};
	}

	/** 테두리 있는 판. */
	public static void panel(GuiGraphicsExtractor g, int x, int y, int w, int h, int fill, int border) {
		g.fill(x, y, x + w, y + h, border);
		g.fill(x + 1, y + 1, x + w - 1, y + h - 1, fill);
	}

	public static void item(GuiGraphicsExtractor g, ItemStack stack, int x, int y) {
		g.item(stack, x, y);
	}

	public static ItemStack stack(String id, int count) {
		Identifier identifier = id == null ? null : Identifier.tryParse(id);
		Item item = identifier == null ? Items.PAPER : BuiltInRegistries.ITEM.getValue(identifier);
		return new ItemStack(item == Items.AIR ? Items.BARRIER : item, Math.max(1, count));
	}

	public static String formatCoins(long value) {
		return String.format("%,d", value);
	}

	/** 글자 폭 기준 줄바꿈 (한글은 공백이 없어도 자릅니다). */
	public static List<String> wrap(Font font, String text, int width) {
		List<String> lines = new ArrayList<>();
		StringBuilder line = new StringBuilder();
		for (int i = 0; i < text.length(); i++) {
			char c = text.charAt(i);
			if (c == '\n') {
				lines.add(line.toString());
				line.setLength(0);
				continue;
			}
			line.append(c);
			if (font.width(line.toString()) > width) {
				line.setLength(line.length() - 1);
				lines.add(line.toString());
				line.setLength(0);
				if (c != ' ') {
					line.append(c);
				}
			}
		}
		if (!line.isEmpty()) {
			lines.add(line.toString());
		}
		return lines;
	}
}
