package com.wildrpg;

import com.wildrpg.boss.BossRegistry;
import com.wildrpg.command.WildRpgCommands;
import com.wildrpg.data.GameData;
import com.wildrpg.event.WildRpgEvents;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModBlocks;
import com.wildrpg.registry.ModComponents;
import com.wildrpg.registry.ModItems;
import com.wildrpg.registry.ModSounds;
import net.fabricmc.api.ModInitializer;
import net.minecraft.resources.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * WildRPG 1단계: 코인, 상점, 매일 의뢰, 대장장이 강화, RPG HUD.
 * 기획 기준 문서: docs/plan.md
 */
public class WildRpgMod implements ModInitializer {
	public static final String MOD_ID = "wildrpg";
	public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

	@Override
	public void onInitialize() {
		ModComponents.init();
		ModSounds.init();
		ModBlocks.init();
		ModItems.init();
		BossRegistry.init();
		com.wildrpg.collection.CompanionEntities.init();
		ModAttachments.init();
		ModNetworking.init();
		GameData.init();
		WildRpgEvents.init();
		WildRpgCommands.init();
		LOGGER.info("WildRPG loaded");
	}

	public static Identifier id(String path) {
		return Identifier.fromNamespaceAndPath(MOD_ID, path);
	}
}
