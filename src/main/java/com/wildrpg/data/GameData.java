package com.wildrpg.data;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.wildrpg.WildRpgMod;
import java.io.Reader;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.fabricmc.fabric.api.resource.v1.DataResourceLoader;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;

/**
 * data/wildrpg/ 아래 1단계 JSON 4종을 읽습니다. 데이터팩으로 덮어쓸 수 있고 /reload 로 다시 읽힙니다.
 */
public final class GameData {
	public static ShopCatalog shop = ShopCatalog.EMPTY;
	public static QuestConfig quests = QuestConfig.EMPTY;
	public static MobCoinTable mobCoins = MobCoinTable.EMPTY;
	public static ForgeConfig forge = ForgeConfig.EMPTY;

	private GameData() {
	}

	public static void init() {
		DataResourceLoader.get().registerReloadListener(WildRpgMod.id("game_data"), (ResourceManagerReloadListener) GameData::reload);
	}

	private static void reload(ResourceManager manager) {
		read(manager, "shop/shop_catalog.json").ifPresent(json -> shop = ShopCatalog.parse(json));
		read(manager, "quests/daily_quests.json").ifPresent(json -> quests = QuestConfig.parse(json));
		read(manager, "economy/mob_coin_table.json").ifPresent(json -> mobCoins = MobCoinTable.parse(json));
		read(manager, "enhancement/forge_config.json").ifPresent(json -> forge = ForgeConfig.parse(json));
		WildRpgMod.LOGGER.info("WildRPG data loaded: {} shop items, {} quests, {} mob rewards, {} forge levels",
				shop.items().size(), quests.allQuests().size(), mobCoins.mobs().size(), forge.levels().size());
	}

	private static Optional<JsonObject> read(ResourceManager manager, String path) {
		Identifier id = WildRpgMod.id(path);
		Optional<Resource> resource = manager.getResource(id);
		if (resource.isEmpty()) {
			WildRpgMod.LOGGER.warn("Missing data file {}", id);
			return Optional.empty();
		}
		try (Reader reader = resource.get().openAsReader()) {
			return Optional.of(JsonParser.parseReader(reader).getAsJsonObject());
		} catch (Exception e) {
			WildRpgMod.LOGGER.error("Failed to read {}", id, e);
			return Optional.empty();
		}
	}

	// ---------- 작은 JSON 도우미 ----------

	static String str(JsonObject o, String key, String def) {
		JsonElement e = o.get(key);
		return e == null || e.isJsonNull() ? def : e.getAsString();
	}

	static int integer(JsonObject o, String key, int def) {
		JsonElement e = o.get(key);
		return e == null || e.isJsonNull() ? def : e.getAsInt();
	}

	static double dbl(JsonObject o, String key, double def) {
		JsonElement e = o.get(key);
		return e == null || e.isJsonNull() ? def : e.getAsDouble();
	}

	static boolean bool(JsonObject o, String key, boolean def) {
		JsonElement e = o.get(key);
		return e == null || e.isJsonNull() ? def : e.getAsBoolean();
	}

	static List<JsonObject> objects(JsonObject o, String key) {
		List<JsonObject> out = new ArrayList<>();
		JsonElement e = o.get(key);
		if (e != null && e.isJsonArray()) {
			for (JsonElement x : e.getAsJsonArray()) {
				out.add(x.getAsJsonObject());
			}
		}
		return out;
	}

	static List<String> strings(JsonObject o, String key) {
		List<String> out = new ArrayList<>();
		JsonElement e = o.get(key);
		if (e != null && e.isJsonArray()) {
			for (JsonElement x : e.getAsJsonArray()) {
				out.add(x.getAsString());
			}
		}
		return out;
	}

	// ---------- 데이터 모델 ----------

	public record ItemReward(String itemId, int count) {
		static List<ItemReward> list(JsonObject o, String key) {
			List<ItemReward> out = new ArrayList<>();
			for (JsonObject x : objects(o, key)) {
				out.add(new ItemReward(str(x, "item_id", "minecraft:air"), integer(x, "count", 1)));
			}
			return out;
		}
	}

	public record Unlock(String type, String bossId, int minLevel) {
		static Unlock parse(JsonObject o) {
			if (o == null) {
				return new Unlock("none", "", 0);
			}
			return new Unlock(str(o, "type", "none"), str(o, "boss_id", ""), integer(o, "min_level", 0));
		}
	}

	public record ShopItem(String id, String category, String itemId, int count, List<String> bundleItems, String nameKey,
			String descriptionKey, String rarity, int price, boolean dailyDealEligible, int maxBuyPerClick, Unlock unlock,
			String service, String icon, String potion) {
	}

	public record SellRate(String itemId, int unitCount, int coins) {
	}

	public record ShopCatalog(List<String> dealPool, int dealDiscountPercent, int resetHourUtc, List<String> categories,
			List<ShopItem> items, List<SellRate> sellRates) {
		public static final ShopCatalog EMPTY = new ShopCatalog(List.of(), 30, 15, List.of(), List.of(), List.of());

		static ShopCatalog parse(JsonObject json) {
			JsonObject deal = json.has("daily_deal_config") ? json.getAsJsonObject("daily_deal_config") : new JsonObject();
			List<String> categories = new ArrayList<>();
			for (JsonObject c : objects(json, "categories")) {
				categories.add(str(c, "id", ""));
			}
			List<ShopItem> items = new ArrayList<>();
			for (JsonObject o : objects(json, "items")) {
				String potion = null;
				if (o.has("components")) {
					JsonObject comps = o.getAsJsonObject("components");
					if (comps.has("minecraft:potion_contents")) {
						potion = str(comps.getAsJsonObject("minecraft:potion_contents"), "potion", null);
					}
				}
				items.add(new ShopItem(
						str(o, "id", ""), str(o, "category", "gear"), str(o, "item_id", null), integer(o, "count", 1),
						strings(o, "bundle_items"), str(o, "name_key", "item.wildrpg.shop." + str(o, "id", "")),
						str(o, "description_key", ""), str(o, "rarity", "common"), integer(o, "price", 0),
						bool(o, "daily_deal_eligible", false), Math.max(1, integer(o, "max_buy_per_click", 1)),
						Unlock.parse(o.has("unlock_condition") ? o.getAsJsonObject("unlock_condition") : null),
						str(o, "service", null), str(o, "icon", null), potion));
			}
			List<SellRate> rates = new ArrayList<>();
			for (JsonObject o : objects(json, "quick_sell_rates")) {
				rates.add(new SellRate(str(o, "item_id", ""), Math.max(1, integer(o, "unit_count", 1)), integer(o, "coins", 0)));
			}
			return new ShopCatalog(strings(deal, "pool_ids"), integer(deal, "discount_percent", 30),
					integer(deal, "reset_hour_utc", 15), categories, items, rates);
		}

		public Optional<ShopItem> find(String id) {
			return items.stream().filter(i -> i.id().equals(id)).findFirst();
		}

		public Optional<SellRate> sellRate(String itemId) {
			return sellRates.stream().filter(r -> r.itemId().equals(itemId)).findFirst();
		}
	}

	public record QuestDef(String id, String type, String titleKey, String descriptionKey, String target, int required,
			String icon, int minLevel, int rewardCoins, int rewardXp, List<ItemReward> rewardItems) {
	}

	public record QuestConfig(int slots, int resetHourUtc, int rerollCost, int allClearCoins, int allClearXp,
			List<ItemReward> allClearItems, Map<String, List<QuestDef>> pools) {
		public static final QuestConfig EMPTY = new QuestConfig(3, 15, 15, 40, 150, List.of(), Map.of());

		static QuestConfig parse(JsonObject json) {
			JsonObject bonus = json.has("all_clear_bonus") ? json.getAsJsonObject("all_clear_bonus") : new JsonObject();
			Map<String, List<QuestDef>> pools = new LinkedHashMap<>();
			JsonObject poolsJson = json.has("pools") ? json.getAsJsonObject("pools") : new JsonObject();
			for (Map.Entry<String, JsonElement> entry : poolsJson.entrySet()) {
				List<QuestDef> list = new ArrayList<>();
				for (JsonElement e : entry.getValue().getAsJsonArray()) {
					JsonObject o = e.getAsJsonObject();
					JsonObject rewards = o.has("rewards") ? o.getAsJsonObject("rewards") : new JsonObject();
					list.add(new QuestDef(str(o, "id", ""), str(o, "type", ""), str(o, "title_key", ""),
							str(o, "description_key", ""), str(o, "target", ""), Math.max(1, integer(o, "required_count", 1)),
							str(o, "icon", "minecraft:paper"), integer(o, "min_adventure_level", 0),
							integer(rewards, "coins", 0), integer(rewards, "adventure_xp", 0), ItemReward.list(rewards, "items")));
				}
				pools.put(entry.getKey(), list);
			}
			return new QuestConfig(integer(json, "active_contract_slots", 3), integer(json, "reset_hour_utc", 15),
					integer(json, "reroll_cost_coins", 15), integer(bonus, "coins", 40), integer(bonus, "adventure_xp", 150),
					ItemReward.list(bonus, "items"), pools);
		}

		public List<QuestDef> allQuests() {
			List<QuestDef> out = new ArrayList<>();
			pools.values().forEach(out::addAll);
			return out;
		}

		public Optional<QuestDef> find(String id) {
			return allQuests().stream().filter(q -> q.id().equals(id)).findFirst();
		}

		public List<String> poolNames() {
			return new ArrayList<>(pools.keySet());
		}
	}

	public record MobReward(String entityId, int minCoins, int maxCoins, double dropChance, int xp) {
	}

	public record BossReward(String entityId, int coins, int firstClearBonus, int xp) {
	}

	public record OreReward(String blockTag, int coins) {
	}

	public record MobCoinTable(List<MobReward> mobs, List<BossReward> bosses, List<OreReward> ores, double nightMultiplier,
			boolean playerKillRequired, boolean ignorePlayerPlacedOres) {
		public static final MobCoinTable EMPTY = new MobCoinTable(List.of(), List.of(), List.of(), 1.5, true, true);

		static MobCoinTable parse(JsonObject json) {
			List<MobReward> mobs = new ArrayList<>();
			for (JsonObject o : objects(json, "vanilla_mobs")) {
				mobs.add(new MobReward(str(o, "entity_id", ""), integer(o, "min_coins", 0), integer(o, "max_coins", 0),
						dbl(o, "drop_chance", 1.0), integer(o, "adventure_xp", 0)));
			}
			List<BossReward> bosses = new ArrayList<>();
			for (JsonObject o : objects(json, "wildrpg_bosses")) {
				bosses.add(new BossReward(str(o, "entity_id", ""), integer(o, "coins", 0), integer(o, "first_clear_bonus", 0),
						integer(o, "adventure_xp", 0)));
			}
			List<OreReward> ores = new ArrayList<>();
			for (JsonObject o : objects(json, "ore_rewards")) {
				ores.add(new OreReward(str(o, "block_tag", ""), integer(o, "coins", 0)));
			}
			JsonObject mods = json.has("modifiers") ? json.getAsJsonObject("modifiers") : new JsonObject();
			JsonObject anti = json.has("anti_farm_policy") ? json.getAsJsonObject("anti_farm_policy") : new JsonObject();
			return new MobCoinTable(mobs, bosses, ores, dbl(mods, "night_multiplier", 1.5),
					bool(anti, "player_kill_required", true), bool(json, "ore_rewards_ignore_player_placed", true));
		}
	}

	public record ForgeLevel(int targetLevel, int costCoins, int successPercent, int dropPercent, double attackBonus) {
	}

	public record ForgeConfig(int maxLevel, int stoneBonusPercent, int legendaryStoneBonusPercent, List<ForgeLevel> levels) {
		public static final ForgeConfig EMPTY = new ForgeConfig(10, 10, 20, List.of());

		static ForgeConfig parse(JsonObject json) {
			List<ForgeLevel> levels = new ArrayList<>();
			for (JsonObject o : objects(json, "levels")) {
				levels.add(new ForgeLevel(integer(o, "target_level", 1), integer(o, "cost_coins", 0),
						integer(o, "success_percent", 100), integer(o, "drop_percent", 0), dbl(o, "attack_bonus_flat", 0)));
			}
			return new ForgeConfig(integer(json, "max_level", 10), integer(json, "stone_bonus_percent", 10),
					integer(json, "legendary_stone_bonus_percent", 20), levels);
		}

		public Optional<ForgeLevel> level(int target) {
			return levels.stream().filter(l -> l.targetLevel() == target).findFirst();
		}

		public double attackBonusAt(int level) {
			return level <= 0 ? 0 : level(level).map(ForgeLevel::attackBonus).orElse(0.0);
		}
	}

	/** 클라이언트로 보내는 화면 데이터를 만들 때 쓰는 작은 빌더. */
	public static JsonArray array() {
		return new JsonArray();
	}
}
