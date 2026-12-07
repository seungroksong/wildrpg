package com.wildrpg.client.screen;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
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

/** 모험 스킬 트리 (기획서 8절). K 키. 4계열 세로 줄, 각 줄 위에서 아래로 해금. */
public class SkillScreen extends RpgScreen {
	private static final int W = 340;
	private static final int H = 214;
	private static final int COL_W = 82;
	private static final int NODE_H = 38;
	private static final String[] BRANCHES = {"warrior", "hunter", "miner", "explorer"};
	private static final int[] BRANCH_COLORS = {0xFFF87171, 0xFF6EE7A0, 0xFF93C5FD, 0xFFFACC15};

	public SkillScreen(JsonObject data) {
		super(Component.translatable("gui.wildrpg.codex.skills"), data, W, H);
	}

	@Override
	public String screenId() {
		return "skills";
	}

	private List<JsonObject> skillsOf(String branch) {
		List<JsonObject> list = new ArrayList<>();
		for (JsonElement e : data.getAsJsonArray("skills")) {
			JsonObject o = e.getAsJsonObject();
			if (branch.equals(s(o, "branch"))) {
				list.add(o);
			}
		}
		return list;
	}

	private int nodeX(int col) {
		return left + 7 + col * COL_W;
	}

	private int nodeY(int row) {
		return top + 40 + row * NODE_H;
	}

	@Override
	protected void buildWidgets() {
		for (int col = 0; col < BRANCHES.length; col++) {
			List<JsonObject> skills = skillsOf(BRANCHES[col]);
			for (int row = 0; row < skills.size(); row++) {
				JsonObject sk = skills.get(row);
				String id = s(sk, "id");
				Button plus = Button.builder(Component.literal("+"),
								b -> ClientPlayNetworking.send(new Payloads.RpgAction("learn_skill", id)))
						.pos(nodeX(col) + COL_W - 22, nodeY(row) + 18).size(14, 14).build();
				plus.active = b(sk, "can_learn");
				addRenderableWidget(plus);
			}
		}
	}

	@Override
	protected void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		Gfx.panel(g, left, top, W, H, 0xFF231E2B, 0xFF5B4A73);
		g.text(font, title, left + 8, top + 7, Gfx.GOLD, true);
		Component pts = Component.translatable("gui.wildrpg.skills.points", Math.max(0, i(data, "points")));
		g.text(font, pts, left + W - 8 - font.width(pts), top + 7, i(data, "points") > 0 ? Gfx.GREEN : Gfx.MUTED, true);

		for (int col = 0; col < BRANCHES.length; col++) {
			int x = nodeX(col);
			int color = BRANCH_COLORS[col];
			List<JsonObject> skills = skillsOf(BRANCHES[col]);
			int spent = skills.isEmpty() ? 0 : i(skills.getFirst(), "branch_points");
			g.fill(x, top + 20, x + COL_W - 6, top + 34, 0xFF15121A);
			g.text(font, Component.translatable("skill.wildrpg.branch." + BRANCHES[col]), x + 4, top + 23, color, true);
			String sp = String.valueOf(spent);
			g.text(font, sp, x + COL_W - 10 - font.width(sp), top + 23, Gfx.TEXT, false);

			for (int row = 0; row < skills.size(); row++) {
				JsonObject sk = skills.get(row);
				int y = nodeY(row);
				boolean ult = b(sk, "ultimate");
				boolean reachable = i(sk, "branch_points") >= i(sk, "required");
				int rank = i(sk, "rank");
				int border = ult ? Gfx.EPIC : rank > 0 ? color : 0xFF4A4256;
				int fill = rank > 0 ? 0xFF2F2838 : reachable ? 0xFF262030 : 0xFF19161E;
				Gfx.panel(g, x, y, COL_W - 6, NODE_H - 4, fill, border);
				// 줄 잇기
				if (row > 0) {
					g.fill(x + 8, y - 4, x + 10, y, reachable ? color : 0xFF4A4256);
				}
			}
		}
	}

	@Override
	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		for (int col = 0; col < BRANCHES.length; col++) {
			List<JsonObject> skills = skillsOf(BRANCHES[col]);
			for (int row = 0; row < skills.size(); row++) {
				JsonObject sk = skills.get(row);
				int x = nodeX(col);
				int y = nodeY(row);
				boolean reachable = i(sk, "branch_points") >= i(sk, "required");
				Component name = Component.translatable("skill.wildrpg." + s(sk, "id"));
				List<String> lines = Gfx.wrap(font, name.getString(), COL_W - 12);
				g.text(font, lines.isEmpty() ? "" : lines.getFirst(), x + 4, y + 4, reachable ? Gfx.TEXT : Gfx.MUTED, true);
				// 단계 점
				int max = i(sk, "max");
				int rank = i(sk, "rank");
				for (int n = 0; n < max; n++) {
					int px = x + 4 + n * 8;
					g.fill(px, y + 22, px + 6, y + 28, n < rank ? BRANCH_COLORS[col] : 0xFF3A3346);
				}

				if (mouseX >= x && mouseX < x + COL_W - 6 && mouseY >= y && mouseY < y + NODE_H - 4) {
					List<FormattedCharSequence> tip = new ArrayList<>();
					tip.add(name.copy().withStyle(b(sk, "ultimate") ? ChatFormatting.LIGHT_PURPLE : ChatFormatting.GOLD).getVisualOrderText());
					for (String line : Gfx.wrap(font, Component.translatable("skill.wildrpg." + s(sk, "id") + ".desc").getString(), 180)) {
						tip.add(Component.literal(line).getVisualOrderText());
					}
					tip.add(Component.translatable("gui.wildrpg.skills.rank", rank, max).withStyle(ChatFormatting.GRAY).getVisualOrderText());
					if (!reachable) {
						tip.add(Component.translatable("gui.wildrpg.skills.requires", i(sk, "required"),
								Component.translatable("skill.wildrpg.branch." + BRANCHES[col])).withStyle(ChatFormatting.RED).getVisualOrderText());
					}
					g.setTooltipForNextFrame(tip, mouseX, mouseY);
				}
			}
		}
		Component hint = Component.translatable("gui.wildrpg.skills.hint");
		g.text(font, hint, left + 8, top + H - 13, Gfx.MUTED, false);
	}
}
