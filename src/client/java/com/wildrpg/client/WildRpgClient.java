package com.wildrpg.client;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.InputConstants;
import com.wildrpg.WildRpgMod;
import com.wildrpg.client.hud.RpgHud;
import com.wildrpg.client.screen.AppraiserScreen;
import com.wildrpg.client.screen.ForgeScreen;
import com.wildrpg.client.screen.QuestScreen;
import com.wildrpg.client.screen.RpgScreen;
import com.wildrpg.client.screen.ShopScreen;
import com.wildrpg.client.screen.SkillScreen;
import com.wildrpg.client.voxel.CosmeticLayer;
import com.wildrpg.client.voxel.VoxelRenderer;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityRenderLayerRegistrationCallback;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import com.wildrpg.collection.CompanionEntities;
import com.wildrpg.forge.ForgeService;
import com.wildrpg.network.Payloads;
import com.wildrpg.registry.ModComponents;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.item.v1.ItemTooltipCallback;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.ChatFormatting;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import org.lwjgl.sdl.SDLScancode;

public class WildRpgClient implements ClientModInitializer {
	public static final KeyMapping.Category CATEGORY = KeyMapping.Category.register(WildRpgMod.id("keys"));

	/** O: 의뢰 트래커 접기/펼치기 (기획서 5-1). */
	public static final KeyMapping TOGGLE_TRACKER = KeyMappingHelper.registerKeyMapping(new KeyMapping(
			"key.wildrpg.toggle_tracker", InputConstants.Type.KEYBOARD, SDLScancode.SDL_SCANCODE_O, CATEGORY));

	/** J: 매일 의뢰 창 열기. */
	public static final KeyMapping OPEN_QUESTS = KeyMappingHelper.registerKeyMapping(new KeyMapping(
			"key.wildrpg.open_quests", InputConstants.Type.KEYBOARD, SDLScancode.SDL_SCANCODE_J, CATEGORY));

	/** K: 모험 스킬 트리 열기 (2단계). */
	public static final KeyMapping OPEN_SKILLS = KeyMappingHelper.registerKeyMapping(new KeyMapping(
			"key.wildrpg.open_skills", InputConstants.Type.KEYBOARD, SDLScancode.SDL_SCANCODE_K, CATEGORY));

	/** U: 옷장·마구간 (4단계). */
	public static final KeyMapping OPEN_WARDROBE = KeyMappingHelper.registerKeyMapping(new KeyMapping(
			"key.wildrpg.open_wardrobe", InputConstants.Type.KEYBOARD, SDLScancode.SDL_SCANCODE_U, CATEGORY));

	/** B: 도감 (보스·몹·수집). */
	public static final KeyMapping OPEN_CODEX = KeyMappingHelper.registerKeyMapping(new KeyMapping(
			"key.wildrpg.open_codex", InputConstants.Type.KEYBOARD, SDLScancode.SDL_SCANCODE_B, CATEGORY));

	/** R: 탄 탈것의 기술 (흑철 늑대 포효, 폭풍 그리폰 돌진, 공허 비룡 브레스). */
	public static final KeyMapping MOUNT_SKILL = KeyMappingHelper.registerKeyMapping(new KeyMapping(
			"key.wildrpg.mount_skill", InputConstants.Type.KEYBOARD, SDLScancode.SDL_SCANCODE_R, CATEGORY));

	@Override
	public void onInitializeClient() {
		BossRenderers.init();
		EntityRendererRegistry.register(CompanionEntities.FLYING_MOUNT, ctx -> new VoxelRenderer<>(ctx, "void_wyvern", 1.6F));
		EntityRendererRegistry.register(CompanionEntities.GROUND_MOUNT, ctx -> new VoxelRenderer<>(ctx, "dire_wolf", 0.8F));
		LivingEntityRenderLayerRegistrationCallback.EVENT.register((type, renderer, helper, ctx) -> {
			if (renderer instanceof AvatarRenderer<?> avatar) {
				helper.register(new CosmeticLayer(avatar));
			}
		});
		EntityRendererRegistry.register(CompanionEntities.PET, ctx -> new VoxelRenderer<>(ctx, "spore_buddy", 0.35F));
		HudElementRegistry.attachElementBefore(VanillaHudElements.CHAT, WildRpgMod.id("rpg_hud"), RpgHud::extract);

		ClientPlayNetworking.registerGlobalReceiver(Payloads.OpenScreen.TYPE, (payload, context) -> {
			JsonObject json = JsonParser.parseString(payload.json()).getAsJsonObject();
			Minecraft mc = context.client();
			// 같은 화면이 이미 열려 있으면 내용만 새로고침
			if (mc.gui.screen() instanceof RpgScreen current && current.screenId().equals(payload.screen())) {
				current.update(json);
				return;
			}
			switch (payload.screen()) {
				case "shop" -> mc.gui.setScreen(new ShopScreen(json));
				case "quests" -> mc.gui.setScreen(new QuestScreen(json));
				case "forge" -> mc.gui.setScreen(new ForgeScreen(json));
				case "skills" -> mc.gui.setScreen(new SkillScreen(json));
				case "appraiser" -> mc.gui.setScreen(new AppraiserScreen(json));
				case "codex" -> mc.gui.setScreen(new com.wildrpg.client.screen.CodexScreen(json));
				case "bank" -> mc.gui.setScreen(new com.wildrpg.client.screen.BankScreen(json));
				case "wardrobe" -> mc.gui.setScreen(new com.wildrpg.client.screen.WardrobeScreen(json));
				default -> WildRpgMod.LOGGER.warn("Unknown screen {}", payload.screen());
			}
		});
		ClientPlayNetworking.registerGlobalReceiver(Payloads.ForgeResult.TYPE, (payload, context) -> {
			if (context.client().gui.screen() instanceof ForgeScreen forge) {
				forge.onResult(payload.outcome(), payload.newLevel());
			}
		});

		ClientTickEvents.END_CLIENT_TICK.register(client -> {
			com.wildrpg.client.voxel.DevShots.tick(client);
			while (TOGGLE_TRACKER.consumeClick()) {
				RpgHud.trackerVisible = !RpgHud.trackerVisible;
				ClientSounds.tabSwitch();
			}
			while (OPEN_SKILLS.consumeClick()) {
				if (client.getConnection() != null) {
					ClientPlayNetworking.send(new Payloads.RequestScreen("skills"));
				}
			}
			while (OPEN_CODEX.consumeClick()) {
				if (client.getConnection() != null) {
					ClientPlayNetworking.send(new Payloads.RequestScreen("codex"));
				}
			}
			while (OPEN_WARDROBE.consumeClick()) {
				if (client.getConnection() != null) {
					ClientPlayNetworking.send(new Payloads.RequestScreen("wardrobe"));
				}
			}
			while (MOUNT_SKILL.consumeClick()) {
				if (client.getConnection() != null && client.player != null && client.player.getVehicle() != null) {
					ClientPlayNetworking.send(new Payloads.RpgAction("mount_skill", ""));
				}
			}
			while (OPEN_QUESTS.consumeClick()) {
				if (client.getConnection() != null) {
					ClientPlayNetworking.send(new Payloads.RequestScreen("quests"));
				}
			}
		});

		ItemTooltipCallback.EVENT.register((stack, context, flag, lines) -> {
			int level = ForgeService.levelOf(stack);
			if (level > 0) {
				lines.add(1, Component.translatable("tooltip.wildrpg.enhance_level", level).withStyle(ChatFormatting.GOLD));
			}
			String appraisal = stack.get(ModComponents.APPRAISAL);
			if (appraisal != null) {
				String[] parts = appraisal.split("\\|");
				if (parts.length == 3) {
					lines.add(Math.min(lines.size(), 1), Component.translatable("tooltip.wildrpg.appraisal",
							Component.translatable("rarity.wildrpg." + parts[2])).withColor(Gfx.rarityColor(parts[2])));
				}
			}
		});
	}
}
