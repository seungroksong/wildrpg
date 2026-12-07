package com.wildrpg.shop;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.wildrpg.data.GameData;
import com.wildrpg.data.GameData.SellRate;
import com.wildrpg.data.GameData.ShopCatalog;
import com.wildrpg.data.GameData.ShopItem;
import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.economy.RpgState;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.skill.SkillService;
import com.wildrpg.util.InventoryUtil;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.enchantment.EnchantmentHelper;

/** 상점 GUI 서버 로직 (기획서 5-2, 7-1). */
public final class ShopService {
	private ShopService() {
	}

	public static void open(ServerPlayer player) {
		ModNetworking.openScreen(player, "shop", buildView(player).toString());
	}

	/** 오늘의 특가 품목 ID. 날짜마다 풀에서 하나를 고릅니다. */
	public static String todaysDeal() {
		ShopCatalog shop = GameData.shop;
		if (shop.dealPool().isEmpty()) {
			return "";
		}
		long day = RpgState.dayIndex(shop.resetHourUtc());
		long mixed = day * 0x9E3779B97F4A7C15L;
		int index = (int) Math.floorMod(mixed ^ (mixed >>> 29), (long) shop.dealPool().size());
		return shop.dealPool().get(index);
	}

	public static int priceOf(ShopItem item) {
		if (item.dailyDealEligible() && item.id().equals(todaysDeal())) {
			return Math.max(1, Math.round(item.price() * (100 - GameData.shop.dealDiscountPercent()) / 100.0F));
		}
		return item.price();
	}

	/** 해금되지 않았으면 이유(번역 키 + 인자), 해금됐으면 empty. */
	public static Optional<Component> lockReason(ServerPlayer player, ShopItem item) {
		PlayerRpgData data = RpgState.get(player);
		return switch (item.unlock().type()) {
			case "boss_defeated" -> data.unlockedBosses().contains(item.unlock().bossId())
					? Optional.empty()
					: Optional.of(Component.translatable("gui.wildrpg.shop.unlock.boss",
							Component.translatable(bossNameKey(item.unlock().bossId()))));
			case "adventure_level" -> data.adventureLevel() >= item.unlock().minLevel()
					? Optional.empty()
					: Optional.of(Component.translatable("gui.wildrpg.shop.unlock.level", item.unlock().minLevel()));
			default -> Optional.empty();
		};
	}

	static String bossNameKey(String bossId) {
		Identifier id = Identifier.tryParse(bossId);
		return id == null ? bossId : "entity." + id.getNamespace() + "." + id.getPath();
	}

	private static JsonObject buildView(ServerPlayer player) {
		ShopCatalog shop = GameData.shop;
		JsonObject root = new JsonObject();
		root.addProperty("deal", todaysDeal());
		root.addProperty("discount", shop.dealDiscountPercent());

		JsonArray cats = new JsonArray();
		shop.categories().forEach(cats::add);
		root.add("categories", cats);

		JsonArray items = new JsonArray();
		for (ShopItem item : shop.items()) {
			JsonObject o = new JsonObject();
			o.addProperty("id", item.id());
			// "오늘의 특가" 탭은 특가 대상 품목 전체를 보여 주고, 오늘 할인 품목을 맨 앞에 둡니다.
			o.addProperty("category", item.category());
			o.addProperty("icon", iconOf(item));
			o.addProperty("count", item.count());
			o.addProperty("name_key", item.nameKey());
			o.addProperty("desc_key", item.descriptionKey());
			o.addProperty("rarity", item.rarity());
			o.addProperty("price", item.price());
			o.addProperty("final_price", priceOf(item));
			o.addProperty("deal", item.dailyDealEligible() && item.id().equals(todaysDeal()));
			o.addProperty("deal_eligible", item.dailyDealEligible());
			o.addProperty("max", item.maxBuyPerClick());
			Optional<Component> lock = lockReason(player, item);
			o.addProperty("locked", lock.isPresent());
			o.addProperty("lock_reason", lock.map(Component::getString).orElse(""));
			o.addProperty("service", item.service() != null);
			items.add(o);
		}
		root.add("items", items);

		JsonArray sells = new JsonArray();
		for (SellRate rate : shop.sellRates()) {
			JsonObject o = new JsonObject();
			o.addProperty("item", rate.itemId());
			o.addProperty("unit", rate.unitCount());
			o.addProperty("coins", rate.coins());
			o.addProperty("have", InventoryUtil.count(player, InventoryUtil.item(rate.itemId())));
			sells.add(o);
		}
		root.add("sell", sells);
		return root;
	}

	private static String iconOf(ShopItem item) {
		if (item.icon() != null) {
			return item.icon();
		}
		if (item.itemId() != null) {
			return item.itemId();
		}
		return "minecraft:paper";
	}

	public static void buy(ServerPlayer player, String entryId, int quantity) {
		Optional<ShopItem> found = GameData.shop.find(entryId);
		if (found.isEmpty()) {
			return;
		}
		ShopItem item = found.get();
		int qty = Math.max(1, Math.min(quantity, item.maxBuyPerClick()));

		Optional<Component> lock = lockReason(player, item);
		if (lock.isPresent()) {
			player.sendSystemMessage(lock.get().copy().withStyle(ChatFormatting.RED));
			RpgState.playSound(player, com.wildrpg.registry.ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
			return;
		}
		if (item.service() != null) {
			if ("skill_reset".equals(item.service())) {
				if (!SkillService.hasSpent(player)) {
					player.sendSystemMessage(Component.translatable("message.wildrpg.skill_reset_nothing").withStyle(ChatFormatting.GRAY));
					return;
				}
				int price = priceOf(item);
				if (!RpgState.trySpend(player, price)) {
					player.sendSystemMessage(Component.translatable("message.wildrpg.not_enough_coins", price).withStyle(ChatFormatting.RED));
					return;
				}
				SkillService.reset(player);
				open(player);
				return;
			}
			player.sendSystemMessage(Component.translatable("message.wildrpg.coming_in_stage", 3).withStyle(ChatFormatting.GRAY));
			return;
		}

		long total = (long) priceOf(item) * qty;
		if (!RpgState.trySpend(player, total)) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.not_enough_coins", total).withStyle(ChatFormatting.RED));
			return;
		}

		for (int n = 0; n < qty; n++) {
			deliver(player, item);
		}
		player.sendSystemMessage(Component.translatable("message.wildrpg.bought",
				Component.translatable(item.nameKey()), qty, total).withStyle(ChatFormatting.GREEN));
		open(player);
	}

	private static void deliver(ServerPlayer player, ShopItem item) {
		if (!item.bundleItems().isEmpty()) {
			for (String id : item.bundleItems()) {
				InventoryUtil.give(player, InventoryUtil.item(id), 1);
			}
			return;
		}
		Item base = InventoryUtil.item(item.itemId());
		if (base == Items.AIR) {
			return;
		}
		if (base == Items.ENCHANTED_BOOK) {
			InventoryUtil.give(player, randomEnchantedBook(player));
			return;
		}
		if (item.potion() != null) {
			ItemStack potion = new ItemStack(base, item.count());
			Identifier potionId = Identifier.tryParse(item.potion());
			if (potionId != null) {
				BuiltInRegistries.POTION.get(potionId).ifPresent(holder ->
						potion.set(DataComponents.POTION_CONTENTS, new PotionContents(holder)));
			}
			InventoryUtil.give(player, potion);
			return;
		}
		InventoryUtil.give(player, base, item.count());
	}

	private static ItemStack randomEnchantedBook(ServerPlayer player) {
		int level = 10 + player.getRandom().nextInt(21);
		return EnchantmentHelper.enchantItem(player.getRandom(), new ItemStack(Items.BOOK), level,
				player.registryAccess(), Optional.empty());
	}

	public static void sell(ServerPlayer player, String itemId, boolean all) {
		Optional<SellRate> found = GameData.shop.sellRate(itemId);
		if (found.isEmpty()) {
			return;
		}
		SellRate rate = found.get();
		Item item = InventoryUtil.item(itemId);
		int have = InventoryUtil.count(player, item);
		int units = all ? have / rate.unitCount() : Math.min(1, have / rate.unitCount());
		if (units <= 0) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.sell_need", rate.unitCount(),
					Component.translatable(item.getDescriptionId())).withStyle(ChatFormatting.RED));
			RpgState.playSound(player, com.wildrpg.registry.ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
			return;
		}
		InventoryUtil.remove(player, item, units * rate.unitCount());
		long coins = (long) units * rate.coins();
		RpgState.addCoins(player, coins);
		player.sendSystemMessage(Component.translatable("message.wildrpg.sold", Component.translatable(item.getDescriptionId()),
				units * rate.unitCount(), coins).withStyle(ChatFormatting.GOLD));
		open(player);
	}

	/** 다른 클래스에서 쓰는 목록. */
	public static List<ShopItem> items() {
		return GameData.shop.items();
	}
}
