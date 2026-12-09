package com.wildrpg.dungeon;

import com.wildrpg.WildRpgMod;
import com.wildrpg.economy.RpgState;
import com.wildrpg.event.EliteMobs;
import com.wildrpg.lobby.LobbyManager;
import com.wildrpg.registry.ModItems;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Container;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.Vec3;

/**
 * 던전 (기획서 10절): 던전 게이트 우클릭 → 입장료 50코인 → 던전 차원(wildrpg:dungeon)의 원형 투기장.
 * 몹 웨이브 3회(모험 레벨에 따라 강해짐, 사이 10초) → 보물 상자(코인 100~300, 강화석, 낮은 확률 보호 주문서) → 20초 뒤 로비.
 * 죽거나 차원을 떠나면 보상 없이 로비로. 플레이어마다 따로 투기장(x 로 256칸씩 떨어짐).
 */
public final class DungeonService {
	public static final ResourceKey<Level> DUNGEON = ResourceKey.create(Registries.DIMENSION, WildRpgMod.id("dungeon"));
	public static final String TAG = "wildrpg_dungeon";
	public static final int FEE = 50;
	public static final int WAVES = 3;
	public static final int FLOOR_Y = 80;
	public static final int RADIUS = 14;
	private static final int FIRST_DELAY = 100;
	private static final int WAVE_GAP = 200;
	private static final int LOOT_TIME = 400;
	private static final int TIME_LIMIT = 20 * 60 * 10;

	private static final Map<UUID, Run> RUNS = new HashMap<>();
	/** 죽어서 실패한 사람: 리스폰하면 로비로 보냄. */
	private static final List<UUID> SEND_TO_LOBBY = new ArrayList<>();

	private DungeonService() {
	}

	private static final class Run {
		final int slot;
		final BlockPos center;
		final ServerBossEvent bar;
		final List<UUID> mobs = new ArrayList<>();
		int wave;
		int timer = FIRST_DELAY;
		int age;
		int waveSize;
		boolean cleared;

		Run(int slot) {
			this.slot = slot;
			this.center = new BlockPos(slot * 256, FLOOR_Y, 0);
			this.bar = new ServerBossEvent(UUID.randomUUID(), Component.translatable("bossbar.wildrpg.dungeon.ready"),
					BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10);
		}
	}

	public static boolean inDungeon(ServerPlayer player) {
		return player.level().dimension() == DUNGEON;
	}

	/** 던전 게이트 우클릭. */
	public static void enter(ServerPlayer player) {
		if (RUNS.containsKey(player.getUUID())) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.dungeon.already").withStyle(ChatFormatting.RED));
			return;
		}
		ServerLevel level = player.level().getServer().getLevel(DUNGEON);
		if (level == null) {
			return;
		}
		if (!RpgState.trySpend(player, FEE)) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.dungeon.fee", FEE).withStyle(ChatFormatting.RED));
			return;
		}
		// 로비 밖에서 들어오면 지금 자리를 로비의 '돌아갈 곳'으로 남김 (끝나면 로비로 가니까)
		LobbyManager.rememberReturn(player);
		int slot = 0;
		while (slotUsed(slot)) {
			slot++;
		}
		Run run = new Run(slot);
		buildArena(level, run.center);
		RUNS.put(player.getUUID(), run);
		run.bar.addPlayer(player);
		player.teleport(new TeleportTransition(level, Vec3.atBottomCenterOf(run.center.above()).add(0, 0, 6), Vec3.ZERO, 180, 0, TeleportTransition.DO_NOTHING));
		level.playSound(null, run.center, SoundEvents.END_PORTAL_SPAWN, SoundSource.HOSTILE, 0.6F, 1.2F);
		WildRpgMod.LOGGER.info("Dungeon start: {} slot {}", player.getPlainTextName(), slot);
		player.sendSystemMessage(Component.translatable("message.wildrpg.dungeon.enter").withStyle(ChatFormatting.LIGHT_PURPLE));
	}

	private static boolean slotUsed(int slot) {
		return RUNS.values().stream().anyMatch(r -> r.slot == slot);
	}

	/** 원형 투기장: 흑암 바닥, 보라 유리 테두리, 낮은 벽, 영혼 등불 기둥 6개. 이미 있으면 바닥만 정리. */
	static void buildArena(ServerLevel level, BlockPos c) {
		for (int dx = -RADIUS - 1; dx <= RADIUS + 1; dx++) {
			for (int dz = -RADIUS - 1; dz <= RADIUS + 1; dz++) {
				double d = Math.sqrt(dx * dx + dz * dz);
				if (d > RADIUS + 0.5) {
					continue;
				}
				BlockPos p = c.offset(dx, 0, dz);
				BlockState floor = d < 2.5 ? Blocks.CRYING_OBSIDIAN.defaultBlockState()
						: Math.abs(d - 7) < 0.5 ? Blocks.AMETHYST_BLOCK.defaultBlockState()
						: (dx + dz) % 2 == 0 ? Blocks.POLISHED_BLACKSTONE.defaultBlockState() : Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
				level.setBlockAndUpdate(p.below(), Blocks.OBSIDIAN.defaultBlockState());
				level.setBlockAndUpdate(p, d > RADIUS - 0.5 ? Blocks.STAINED_GLASS.asList().get(DyeColor.PURPLE.getId()).defaultBlockState() : floor);
				for (int h = 1; h <= 6; h++) {
					level.setBlockAndUpdate(p.above(h), d > RADIUS - 0.5 && h <= 2
							? (h == 1 ? Blocks.BLACKSTONE_WALL.defaultBlockState() : Blocks.STAINED_GLASS_PANE.asList().get(DyeColor.PURPLE.getId()).defaultBlockState())
							: Blocks.AIR.defaultBlockState());
				}
			}
		}
		for (int i = 0; i < 6; i++) {
			double a = i * Math.PI / 3;
			BlockPos p = c.offset((int) Math.round(Math.cos(a) * (RADIUS - 2)), 1, (int) Math.round(Math.sin(a) * (RADIUS - 2)));
			level.setBlockAndUpdate(p, Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState());
			level.setBlockAndUpdate(p.above(), Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState());
			level.setBlockAndUpdate(p.above(2), Blocks.SOUL_LANTERN.defaultBlockState());
		}
	}

	public static void tick(MinecraftServer server) {
		// 던전에서 죽은 사람: 부활 직후(AFTER_RESPAWN)에 옮기면 부활 위치로 덮여서, 살아난 다음 틱에 로비로
		for (UUID id : List.copyOf(SEND_TO_LOBBY)) {
			ServerPlayer p = server.getPlayerList().getPlayer(id);
			if (p == null) {
				SEND_TO_LOBBY.remove(id);
			} else if (p.isAlive()) {
				SEND_TO_LOBBY.remove(id);
				LobbyManager.sendToLobby(p);
				WildRpgMod.LOGGER.info("Dungeon: sent {} to lobby after respawn", p.getPlainTextName());
			}
		}
		ServerLevel level = server.getLevel(DUNGEON);
		if (level == null || RUNS.isEmpty()) {
			return;
		}
		for (UUID id : List.copyOf(RUNS.keySet())) {
			Run run = RUNS.get(id);
			ServerPlayer player = server.getPlayerList().getPlayer(id);
			run.age++;
			if (player == null || !player.isAlive() || player.level() != level) {
				fail(level, id, run, player);
				continue;
			}
			if (run.age > TIME_LIMIT) {
				player.sendSystemMessage(Component.translatable("message.wildrpg.dungeon.timeout").withStyle(ChatFormatting.RED));
				fail(level, id, run, player);
				continue;
			}
			// 투기장 밖으로 떨어지면 가운데로
			if (player.getY() < FLOOR_Y - 10) {
				player.resetFallDistance();
				player.teleportTo(run.center.getX() + 0.5, FLOOR_Y + 1, run.center.getZ() + 0.5);
			}
			if (run.cleared) {
				run.timer--;
				run.bar.setProgress(Math.max(0, run.timer / (float) LOOT_TIME));
				if (run.timer <= 0) {
					finish(level, id, run, player);
				}
				continue;
			}
			run.mobs.removeIf(m -> !(level.getEntity(m) instanceof LivingEntity e) || !e.isAlive());
			if (run.wave > 0 && !run.mobs.isEmpty()) {
				run.bar.setName(Component.translatable("bossbar.wildrpg.dungeon.wave", run.wave, WAVES, run.mobs.size()));
				run.bar.setProgress(run.mobs.size() / (float) Math.max(1, run.waveSize));
				// 몹이 놀지 않게 플레이어를 노림
				if (run.age % 40 == 0) {
					for (UUID m : run.mobs) {
						if (level.getEntity(m) instanceof Mob mob && mob.getTarget() == null && !player.isCreative()) {
							mob.setTarget(player);
						}
					}
				}
				continue;
			}
			if (run.wave >= WAVES) {
				clear(level, run, player);
				continue;
			}
			run.timer--;
			run.bar.setName(Component.translatable("bossbar.wildrpg.dungeon.next", run.wave + 1, WAVES, (run.timer + 19) / 20));
			run.bar.setProgress(1 - run.timer / (float) (run.wave == 0 ? FIRST_DELAY : WAVE_GAP));
			if (run.timer <= 0) {
				spawnWave(level, run, player);
			}
		}
	}

	private static void spawnWave(ServerLevel level, Run run, ServerPlayer player) {
		run.wave++;
		int lv = RpgState.get(player).adventureLevel();
		List<EntityType<? extends Mob>> pool = switch (run.wave) {
			case 1 -> List.of(EntityTypes.ZOMBIE, EntityTypes.SKELETON, EntityTypes.SPIDER);
			case 2 -> List.of(EntityTypes.HUSK, EntityTypes.STRAY, EntityTypes.CAVE_SPIDER, EntityTypes.PILLAGER);
			default -> List.of(EntityTypes.VINDICATOR, EntityTypes.WITHER_SKELETON, EntityTypes.WITCH, EntityTypes.BOGGED);
		};
		int count = 2 + run.wave * 2 + lv / 6;
		double hpBoost = lv * 0.04 + (run.wave - 1) * 0.15;
		for (int i = 0; i < count; i++) {
			double a = i * Math.PI * 2 / count + run.wave;
			BlockPos at = run.center.offset((int) Math.round(Math.cos(a) * 9), 1, (int) Math.round(Math.sin(a) * 9));
			Mob mob = pool.get(i % pool.size()).spawn(level, at, EntitySpawnReason.MOB_SUMMONED);
			if (mob == null) {
				continue;
			}
			mob.addTag(TAG);
			mob.setPersistenceRequired();
			boost(mob.getAttribute(Attributes.MAX_HEALTH), hpBoost);
			boost(mob.getAttribute(Attributes.ATTACK_DAMAGE), lv * 0.03);
			mob.setHealth(mob.getMaxHealth());
			if (!player.isCreative()) {
				mob.setTarget(player);
			}
			run.mobs.add(mob.getUUID());
			level.sendParticles(ParticleTypes.REVERSE_PORTAL, at.getX() + 0.5, at.getY() + 1, at.getZ() + 0.5, 20, 0.3, 0.6, 0.3, 0.05);
		}
		// 마지막 웨이브는 정예 하나가 이끔
		if (run.wave == WAVES) {
			Mob leader = EntityTypes.VINDICATOR.spawn(level, run.center.offset(0, 1, -9), EntitySpawnReason.MOB_SUMMONED);
			if (leader != null) {
				leader.addTag(TAG);
				leader.setPersistenceRequired();
				EliteMobs.Trait[] traits = EliteMobs.Trait.values();
				EliteMobs.makeElite(leader, traits[level.getRandom().nextInt(traits.length)]);
				run.mobs.add(leader.getUUID());
			}
		}
		run.waveSize = run.mobs.size();
		run.timer = WAVE_GAP;
		level.playSound(null, run.center, SoundEvents.RAID_HORN.value(), SoundSource.HOSTILE, 1.0F, 1.0F);
		player.sendSystemMessage(Component.translatable("message.wildrpg.dungeon.wave", run.wave, WAVES).withStyle(ChatFormatting.LIGHT_PURPLE));
	}

	private static void boost(AttributeInstance attr, double extra) {
		if (attr != null && extra > 0) {
			attr.addOrReplacePermanentModifier(new AttributeModifier(WildRpgMod.id("dungeon/boost"), extra, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
		}
	}

	/** 3웨이브 클리어: 가운데에 보물 상자, 코인 지급. */
	private static void clear(ServerLevel level, Run run, ServerPlayer player) {
		run.cleared = true;
		WildRpgMod.LOGGER.info("Dungeon clear: {}", player.getPlainTextName());
		run.timer = LOOT_TIME;
		int coins = 100 + level.getRandom().nextInt(201);
		RpgState.addCoins(player, coins);
		RpgState.addXp(player, 60);
		BlockPos chest = run.center.above();
		level.setBlockAndUpdate(chest, Blocks.CHEST.defaultBlockState());
		if (level.getBlockEntity(chest) instanceof Container box) {
			box.setItem(11, new ItemStack(ModItems.ENHANCEMENT_STONE, 1 + level.getRandom().nextInt(2)));
			box.setItem(13, new ItemStack(ModItems.GOLD_COIN, 1));
			if (level.getRandom().nextDouble() < 0.15) {
				box.setItem(15, new ItemStack(ModItems.PROTECTION_SCROLL));
			}
		}
		level.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, chest.getX() + 0.5, chest.getY() + 1, chest.getZ() + 0.5, 60, 0.6, 0.8, 0.6, 0.3);
		level.playSound(null, chest, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1.0F, 1.0F);
		run.bar.setColor(BossEvent.BossBarColor.YELLOW);
		run.bar.setName(Component.translatable("bossbar.wildrpg.dungeon.clear"));
		player.sendSystemMessage(Component.translatable("message.wildrpg.dungeon.clear", coins).withStyle(ChatFormatting.GOLD));
		player.setAttached(com.wildrpg.registry.ModAttachments.DUNGEON_CLEARS,
				player.getAttachedOrElse(com.wildrpg.registry.ModAttachments.DUNGEON_CLEARS, 0) + 1);
	}

	/** 테스트용: 남은 웨이브를 건너뛰고 바로 클리어. */
	public static void forceClear(ServerPlayer player) {
		Run run = RUNS.get(player.getUUID());
		if (run != null && !run.cleared && player.level() instanceof ServerLevel level) {
			removeMobs(level, run);
			run.wave = WAVES;
			clear(level, run, player);
		}
	}

	private static void finish(ServerLevel level, UUID id, Run run, ServerPlayer player) {
		end(level, id, run);
		LobbyManager.sendToLobby(player);
	}

	private static void fail(ServerLevel level, UUID id, Run run, ServerPlayer player) {
		WildRpgMod.LOGGER.info("Dungeon fail: {} wave {} (alive {}, in dungeon {})", id, run.wave,
				player != null && player.isAlive(), player != null && player.level() == level);
		end(level, id, run);
		if (player != null) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.dungeon.fail").withStyle(ChatFormatting.RED));
			if (!player.isAlive()) {
				SEND_TO_LOBBY.add(id);
			} else if (player.level() == level) {
				LobbyManager.sendToLobby(player);
			}
		}
	}

	private static void end(ServerLevel level, UUID id, Run run) {
		removeMobs(level, run);
		level.setBlockAndUpdate(run.center.above(), Blocks.AIR.defaultBlockState());
		run.bar.removeAllPlayers();
		RUNS.remove(id);
	}

	private static void removeMobs(ServerLevel level, Run run) {
		for (UUID m : run.mobs) {
			Entity e = level.getEntity(m);
			if (e != null) {
				e.discard();
			}
		}
		run.mobs.clear();
	}
}
