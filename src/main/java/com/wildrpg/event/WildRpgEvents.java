package com.wildrpg.event;

import com.wildrpg.boss.BossBrain;
import com.wildrpg.boss.BossSpawner;
import com.wildrpg.boss.WildBoss;
import com.wildrpg.collection.CollectionService;
import com.wildrpg.collection.CosmeticEffects;
import com.wildrpg.collection.MountService;
import com.wildrpg.collection.PetService;
import com.wildrpg.data.GameData;
import com.wildrpg.data.GameData.BossReward;
import com.wildrpg.data.GameData.MobCoinTable;
import com.wildrpg.data.GameData.MobReward;
import com.wildrpg.data.GameData.OreReward;
import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.economy.RpgState;
import com.wildrpg.economy.BankService;
import com.wildrpg.forge.AppraiserService;
import com.wildrpg.forge.ForgeService;
import com.wildrpg.skill.SkillService;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import com.wildrpg.lobby.LobbyManager;
import com.wildrpg.quest.QuestService;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModBlocks;
import com.wildrpg.registry.ModItems;
import com.wildrpg.shop.ShopService;
import com.wildrpg.util.InventoryUtil;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;

/** 1단계 게임플레이 이벤트를 한곳에서 등록합니다. */
public final class WildRpgEvents {
	private static final TagKey<Block> ORES = TagKey.create(Registries.BLOCK, Identifier.fromNamespaceAndPath("c", "ores"));

	private WildRpgEvents() {
	}

	public static void init() {
		ServerPlayerEvents.JOIN.register(QuestService::ensureToday);
		ServerPlayerEvents.JOIN.register(SkillService::applyAttributes);
		ServerPlayerEvents.JOIN.register(p -> {
			PetService.summon(p);
			CollectionService.refreshTitle(p);
		});
		ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> {
			PetService.dismiss(handler.player);
			MountService.dismiss(handler.player);
		});
		ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> PetService.summon(newPlayer));
		ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> SkillService.applyAttributes(newPlayer));
		ServerLivingEntityEvents.AFTER_DAMAGE.register((entity, source, baseDamage, damageTaken, blocked) ->
		{
			SkillService.afterDamage(entity, source, blocked);
			CosmeticEffects.onHit(entity, source);
			EliteMobs.afterDamage(entity, source, damageTaken);
		});
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity instanceof AbstractArrow arrow) {
				SkillService.onArrowSpawn(arrow);
			}
			// 서버를 껐다 켜서 주인을 잃은 탈것·펫은 치움
			if (entity.entityTags().contains(MountService.TAG) && !MountService.isTracked(entity) && !PetService.isTracked(entity)) {
				entity.discard();
			}
		});
		ServerLivingEntityEvents.AFTER_DEATH.register(WildRpgEvents::onEntityDeath);
		ServerPlayerEvents.ALLOW_DEATH.register(WildRpgEvents::onPlayerDeath);
		ServerPlayerEvents.AFTER_RESPAWN.register(WildRpgEvents::onRespawn);
		ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> com.wildrpg.dungeon.DungeonService.onRespawn(newPlayer));
		// 로비 마을 보호: 크리에이티브가 아니면 부수기 금지
		PlayerBlockBreakEvents.BEFORE.register((level, player, pos, state, blockEntity) ->
				level.dimension() != LobbyManager.LOBBY || player.isCreative());
		PlayerBlockBreakEvents.AFTER.register((level, player, pos, state, blockEntity) -> {
			if (player instanceof ServerPlayer sp) {
				onBlockBroken(sp, pos, state);
			}
		});
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			BlockState state = level.getBlockState(hit.getBlockPos());
			Block block = state.getBlock();
			boolean ours = block == ModBlocks.MARKET_STALL || block == ModBlocks.QUEST_BOARD || block == ModBlocks.FORGE_ANVIL
					|| block == ModBlocks.APPRAISER_DESK || block == ModBlocks.BANK_VAULT
					|| block == ModBlocks.WARDROBE_MIRROR || block == ModBlocks.DUNGEON_GATE;
			if (ours && !player.isShiftKeyDown()) {
				if (player instanceof ServerPlayer sp) {
					if (block == ModBlocks.MARKET_STALL) {
						ShopService.open(sp);
					} else if (block == ModBlocks.QUEST_BOARD) {
						QuestService.open(sp);
					} else if (block == ModBlocks.APPRAISER_DESK) {
						AppraiserService.open(sp);
					} else if (block == ModBlocks.BANK_VAULT) {
						BankService.open(sp);
					} else if (block == ModBlocks.WARDROBE_MIRROR) {
						com.wildrpg.collection.CollectionService.open(sp);
					} else if (block == ModBlocks.DUNGEON_GATE) {
						com.wildrpg.dungeon.DungeonService.enter(sp);
					} else {
						ForgeService.open(sp);
					}
				}
				return InteractionResult.SUCCESS;
			}
			// 로비 마을 보호: 크리에이티브가 아니면 블록 설치 금지 (상자 열기 등은 허용)
			if (level.dimension() == LobbyManager.LOBBY && !player.isCreative()
					&& player.getItemInHand(hand).getItem() instanceof BlockItem
					&& (player.isShiftKeyDown() || !state.hasBlockEntity())) {
				return InteractionResult.FAIL;
			}
			// 광석 블록 설치 기록 (채굴 코인 어뷰징 방지)
			if (!level.isClientSide() && player.getItemInHand(hand).getItem() instanceof BlockItem blockItem
					&& blockItem.getBlock().defaultBlockState().is(ORES)) {
				markPlacedOre(level, hit.getBlockPos().relative(hit.getDirection()));
			}
			return InteractionResult.PASS;
		});
		UseItemCallback.EVENT.register((player, level, hand) -> {
			if (player instanceof ServerPlayer sp) {
				return ItemUseHandler.onUse(sp, hand);
			}
			return InteractionResult.PASS;
		});
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			ReturnScroll.tick(server);
			LobbyManager.tick(server);
			com.wildrpg.dungeon.DungeonService.tick(server);
			MountService.tick(server);
			PetService.tick(server);
			CosmeticEffects.tick(server);
			int tick = server.getTickCount();
			for (ServerPlayer player : server.getPlayerList().getPlayers()) {
				SkillService.tick(player, tick);
			}
			if (tick % 10 == 0) {
				EliteMobs.tick(server);
			}
			if (tick % 20 == 0) {
				for (ServerPlayer player : server.getPlayerList().getPlayers()) {
					trackExploration(player);
				}
			}
			if (tick % 1200 == 0) {
				BossSpawner.naturalTick(server);
				BankService.tick(server);
				for (ServerPlayer player : server.getPlayerList().getPlayers()) {
					QuestService.ensureToday(player);
				}
			}
		});
	}

	// ---------- 몹 처치 ----------

	private static void onEntityDeath(LivingEntity entity, net.minecraft.world.damagesource.DamageSource source) {
		if (entity instanceof ServerPlayer) {
			return;
		}
		// 보스 보상은 BossRewards 가 참가자 전원에게 줍니다. 분신·졸개는 보상 없음.
		if (entity instanceof WildBoss || entity.entityTags().contains(BossBrain.DECOY_TAG)
				|| entity.entityTags().contains(BossBrain.ADD_TAG)) {
			return;
		}
		if (!(source.getEntity() instanceof ServerPlayer killer)) {
			return;
		}
		String entityId = BuiltInRegistries.ENTITY_TYPE.getKey(entity.getType()).toString();
		MobCoinTable table = GameData.mobCoins;

		Optional<BossReward> boss = table.bosses().stream().filter(b -> b.entityId().equals(entityId)).findFirst();
		if (boss.isPresent()) {
			BossReward b = boss.get();
			boolean first = !RpgState.isBossDefeated(killer, entityId);
			RpgState.set(killer, RpgState.get(killer).withBossUnlocked(entityId));
			RpgState.addCoins(killer, b.coins() + (first ? b.firstClearBonus() : 0));
			RpgState.addXp(killer, b.xp());
		} else {
			Optional<MobReward> mob = table.mobs().stream().filter(m -> m.entityId().equals(entityId)).findFirst();
			if (mob.isPresent()) {
				MobReward m = mob.get();
				boolean elite = EliteMobs.isElite(entity);
				// 던전 몹은 코인 대신 클리어 보물 상자
				boolean dungeon = entity.entityTags().contains(com.wildrpg.dungeon.DungeonService.TAG);
				if (!dungeon && (elite || killer.getRandom().nextDouble() < m.dropChance())) {
					int coins = m.minCoins() + killer.getRandom().nextInt(Math.max(1, m.maxCoins() - m.minCoins() + 1));
					if (isNight(killer.level())) {
						coins = (int) Math.round(coins * table.nightMultiplier());
					}
					if (elite) {
						coins *= EliteMobs.COIN_MULTIPLIER;
					}
					RpgState.addCoins(killer, SkillService.mobCoins(killer, coins));
				}
				if (elite) {
					EliteMobs.onKilled(entity, killer);
				}
				RpgState.addXp(killer, m.xp());
			}
		}
		QuestService.progress(killer, QuestService.KILL, target -> target.equals(entityId), 1);
		com.wildrpg.collection.CodexService.onMobKilled(killer, entityId);
	}

	/** 밤 배율(기획서 6절). 26.x 의 시간 API 이름이 바뀌면 여기만 고치면 됩니다. */
	private static boolean isNight(Level level) {
		return level.isDarkOutside();
	}

	// ---------- 사망 / 리스폰 ----------

	private static boolean onPlayerDeath(ServerPlayer player, net.minecraft.world.damagesource.DamageSource source, float amount) {
		// 불사의 토템이 살려 줄 상황이면 아무것도 하지 않습니다.
		if (player.getMainHandItem().is(Items.TOTEM_OF_UNDYING) || player.getOffhandItem().is(Items.TOTEM_OF_UNDYING)) {
			return true;
		}
		if (InventoryUtil.remove(player, ModItems.SOUL_PROTECTION_VOW, 1)) {
			Inventory inv = player.getInventory();
			List<ItemStack> stash = new ArrayList<>();
			for (int i = 0; i < inv.getContainerSize(); i++) {
				stash.add(inv.getItem(i).copy());
				inv.setItem(i, ItemStack.EMPTY);
			}
			player.setAttached(ModAttachments.SOUL_STASH, stash);
			player.sendSystemMessage(Component.translatable("message.wildrpg.soul_vow_used").withStyle(ChatFormatting.LIGHT_PURPLE));
			return true;
		}
		PlayerRpgData data = RpgState.get(player);
		long lost = data.coins() / 10;
		if (lost > 0) {
			RpgState.set(player, data.withCoins(data.coins() - lost).withDeathLostCoins(data.deathLostCoins() + lost));
			player.sendSystemMessage(Component.translatable("message.wildrpg.death_coin_loss", lost).withStyle(ChatFormatting.RED));
		}
		return true;
	}

	private static void onRespawn(ServerPlayer oldPlayer, ServerPlayer newPlayer, boolean alive) {
		if (alive) {
			return;
		}
		List<ItemStack> stash = oldPlayer.getAttached(ModAttachments.SOUL_STASH);
		if (stash == null) {
			return;
		}
		Inventory inv = newPlayer.getInventory();
		for (int i = 0; i < stash.size(); i++) {
			ItemStack stack = stash.get(i);
			if (stack.isEmpty()) {
				continue;
			}
			if (i < inv.getContainerSize() && inv.getItem(i).isEmpty()) {
				inv.setItem(i, stack.copy());
			} else {
				InventoryUtil.give(newPlayer, stack);
			}
		}
		newPlayer.removeAttached(ModAttachments.SOUL_STASH);
	}

	// ---------- 채굴 ----------

	private static void markPlacedOre(Level level, BlockPos pos) {
		LevelChunk chunk = level.getChunkAt(pos);
		List<Long> list = new ArrayList<>(chunk.getAttachedOrElse(ModAttachments.PLACED_ORES, List.of()));
		long key = pos.asLong();
		if (!list.contains(key)) {
			list.add(key);
			chunk.setAttached(ModAttachments.PLACED_ORES, List.copyOf(list));
		}
	}

	/** 플레이어가 놓은 광석이면 기록을 지우고 true. */
	private static boolean consumePlacedOre(Level level, BlockPos pos) {
		LevelChunk chunk = level.getChunkAt(pos);
		List<Long> list = chunk.getAttached(ModAttachments.PLACED_ORES);
		if (list == null || !list.contains(pos.asLong())) {
			return false;
		}
		List<Long> next = new ArrayList<>(list);
		next.remove(pos.asLong());
		if (next.isEmpty()) {
			chunk.removeAttached(ModAttachments.PLACED_ORES);
		} else {
			chunk.setAttached(ModAttachments.PLACED_ORES, List.copyOf(next));
		}
		return true;
	}

	private static void onBlockBroken(ServerPlayer player, BlockPos pos, BlockState state) {
		if (!state.is(ORES)) {
			return;
		}
		if (GameData.mobCoins.ignorePlayerPlacedOres() && consumePlacedOre(player.level(), pos)) {
			return;
		}
		for (OreReward ore : GameData.mobCoins.ores()) {
			if (state.is(tag(ore.blockTag()))) {
				RpgState.addCoins(player, SkillService.oreCoins(player, ore.coins()));
				break;
			}
		}
		SkillService.onOreBroken(player, pos, state);
		QuestService.progress(player, QuestService.MINE, target -> matchesBlock(state, target), 1);
	}

	private static boolean matchesBlock(BlockState state, String target) {
		if (target.startsWith("#")) {
			return state.is(tag(target.substring(1)));
		}
		return BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString().equals(target);
	}

	private static TagKey<Block> tag(String id) {
		return TagKey.create(Registries.BLOCK, Identifier.parse(id));
	}

	// ---------- 탐험 ----------

	private static void trackExploration(ServerPlayer player) {
		if (player.level().dimension() != Level.OVERWORLD || player.isSpectator()) {
			return;
		}
		long today = QuestService.today();
		ModAttachments.ExploreLog log = player.getAttachedOrCreate(ModAttachments.EXPLORE_LOG);
		if (log.day() != today) {
			log = new ModAttachments.ExploreLog(today, List.of());
		}
		long chunk = player.chunkPosition().pack();
		if (log.chunks().contains(chunk)) {
			return;
		}
		List<Long> chunks = new ArrayList<>(log.chunks());
		chunks.add(chunk);
		player.setAttached(ModAttachments.EXPLORE_LOG, new ModAttachments.ExploreLog(today, List.copyOf(chunks)));
		QuestService.progress(player, QuestService.EXPLORE, target -> true, 1);
	}

	static ServerLevel serverLevel(ServerPlayer player) {
		return (ServerLevel) player.level();
	}
}
