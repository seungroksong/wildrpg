package com.wildrpg.client.screen;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.registry.ModAttachments;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** 서버가 보낸 JSON 으로 그리는 1단계 화면들의 공통 부분. */
public abstract class RpgScreen extends Screen {
	protected JsonObject data;
	protected int left;
	protected int top;
	protected final int panelWidth;
	protected final int panelHeight;

	protected RpgScreen(Component title, JsonObject data, int panelWidth, int panelHeight) {
		super(title);
		this.data = data;
		this.panelWidth = panelWidth;
		this.panelHeight = panelHeight;
	}

	public abstract String screenId();

	/** 서버가 새 데이터를 보내면 위젯을 다시 만듭니다. */
	public void update(JsonObject json) {
		this.data = json;
		this.rebuildWidgets();
	}

	@Override
	protected void init() {
		this.left = (this.width - panelWidth) / 2;
		this.top = (this.height - panelHeight) / 2;
		buildWidgets();
	}

	protected abstract void buildWidgets();

	protected abstract void extractPanel(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta);

	protected void extractOverlay(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
	}

	@Override
	public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		// 배경(흐림)은 26.3 의 Screen 이 이 메서드를 부르기 전에 이미 그립니다. 여기서 또 그리면
		// "Can only blur once per frame" 으로 게임이 꺼집니다.
		extractPanel(g, mouseX, mouseY, delta);
		super.extractRenderState(g, mouseX, mouseY, delta);
		extractOverlay(g, mouseX, mouseY, delta);
	}

	@Override
	public boolean isPauseScreen() {
		return false;
	}

	protected long coins() {
		if (this.minecraft == null || this.minecraft.player == null) {
			return 0;
		}
		PlayerRpgData d = this.minecraft.player.getAttached(ModAttachments.RPG);
		return d == null ? 0 : d.coins();
	}

	// JSON 도우미
	protected static String s(JsonObject o, String k) {
		JsonElement e = o.get(k);
		return e == null || e.isJsonNull() ? "" : e.getAsString();
	}

	protected static int i(JsonObject o, String k) {
		JsonElement e = o.get(k);
		return e == null || e.isJsonNull() ? 0 : e.getAsInt();
	}

	protected static double d(JsonObject o, String k) {
		JsonElement e = o.get(k);
		return e == null || e.isJsonNull() ? 0 : e.getAsDouble();
	}

	protected static boolean b(JsonObject o, String k) {
		JsonElement e = o.get(k);
		return e != null && !e.isJsonNull() && e.getAsBoolean();
	}
}
