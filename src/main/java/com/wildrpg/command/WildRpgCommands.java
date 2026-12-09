package com.wildrpg.command;

import static net.minecraft.commands.Commands.argument;
import static net.minecraft.commands.Commands.literal;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.LongArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.wildrpg.data.PlayerRpgData;
import com.wildrpg.economy.RpgState;
import com.wildrpg.event.EliteMobs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;
import com.wildrpg.forge.ForgeService;
import com.wildrpg.lobby.LobbyManager;
import com.wildrpg.quest.QuestService;
import com.wildrpg.shop.ShopService;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/**
 * /rpg 명령어.
 * - 누구나: /rpg 코인 정보, /rpg quests (의뢰 화면)
 * - 테스트용(크리에이티브 모드 또는 콘솔): /rpg admin ...
 */
public final class WildRpgCommands {
	private WildRpgCommands() {
	}

	public static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, buildContext, selection) -> {
			LiteralArgumentBuilder<CommandSourceStack> root = literal("rpg")
					.executes(WildRpgCommands::info)
					.then(literal("lobby").executes(WildRpgCommands::lobby))
					.then(literal("quests").executes(ctx -> {
						QuestService.open(ctx.getSource().getPlayerOrException());
						return 1;
					}))
					.then(literal("wardrobe").executes(ctx -> {
						com.wildrpg.collection.CollectionService.open(ctx.getSource().getPlayerOrException());
						return 1;
					}))
					.then(literal("codex").executes(ctx -> {
						com.wildrpg.collection.CodexService.open(ctx.getSource().getPlayerOrException());
						return 1;
					}))
					.then(literal("bank").executes(ctx -> {
						com.wildrpg.economy.BankService.open(ctx.getSource().getPlayerOrException());
						return 1;
					}))
					.then(literal("skills").executes(ctx -> {
						com.wildrpg.skill.SkillService.open(ctx.getSource().getPlayerOrException());
						return 1;
					}))
					.then(literal("admin")
							.then(literal("appraiser").executes(ctx -> {
								com.wildrpg.forge.AppraiserService.open(ctx.getSource().getPlayerOrException());
								return 1;
							}))
							.requires(WildRpgCommands::isTester)
							.then(literal("coins").then(argument("amount", LongArgumentType.longArg(0)).executes(ctx -> {
								ServerPlayer p = ctx.getSource().getPlayerOrException();
								RpgState.set(p, RpgState.get(p).withCoins(LongArgumentType.getLong(ctx, "amount")));
								return 1;
							})))
							.then(literal("codexkill").then(argument("key", StringArgumentType.word())
									.then(argument("count", IntegerArgumentType.integer(1, 1000)).executes(ctx -> {
										ServerPlayer p = ctx.getSource().getPlayerOrException();
										for (int n = IntegerArgumentType.getInteger(ctx, "count"); n > 0; n--) {
											com.wildrpg.collection.CodexService.recordKill(p, StringArgumentType.getString(ctx, "key"));
										}
										return 1;
									}))))
							.then(literal("addcoins").then(argument("amount", LongArgumentType.longArg(1)).executes(ctx -> {
								RpgState.addCoins(ctx.getSource().getPlayerOrException(), LongArgumentType.getLong(ctx, "amount"));
								return 1;
							})))
							.then(literal("level").then(argument("level", IntegerArgumentType.integer(1, PlayerRpgData.MAX_LEVEL)).executes(ctx -> {
								ServerPlayer p = ctx.getSource().getPlayerOrException();
								RpgState.set(p, RpgState.get(p).withLevelXp(IntegerArgumentType.getInteger(ctx, "level"), 0));
								return 1;
							})))
							.then(literal("boss").then(argument("boss_id", StringArgumentType.greedyString()).executes(ctx -> {
								ServerPlayer p = ctx.getSource().getPlayerOrException();
								RpgState.set(p, RpgState.get(p).withBossUnlocked(StringArgumentType.getString(ctx, "boss_id")));
								return 1;
							})))
							.then(literal("summon").then(argument("boss", StringArgumentType.word())
									.suggests((c, b) -> net.minecraft.commands.SharedSuggestionProvider.suggest(
											com.wildrpg.boss.BossRegistry.TYPES.keySet().stream().filter(k -> !k.equals("eclipse_twin")), b))
									.executes(ctx -> {
										ServerPlayer p = ctx.getSource().getPlayerOrException();
										net.minecraft.world.phys.Vec3 look = p.getLookAngle();
										com.wildrpg.boss.BossSpawner.spawn((net.minecraft.server.level.ServerLevel) p.level(),
												StringArgumentType.getString(ctx, "boss"), p.position().add(look.x * 8, 0, look.z * 8));
										return 1;
									})))
							.then(literal("equip").then(argument("id", StringArgumentType.word())
									.suggests((c, b) -> net.minecraft.commands.SharedSuggestionProvider.suggest(
											com.wildrpg.collection.Collectibles.ALL.stream().map(com.wildrpg.collection.Collectibles.Entry::id), b))
									.executes(ctx -> {
										ServerPlayer p = ctx.getSource().getPlayerOrException();
										String id = StringArgumentType.getString(ctx, "id");
										com.wildrpg.collection.CollectionService.unlock(p, id);
										com.wildrpg.collection.CollectionService.equip(p, id);
										return 1;
									})))
							.then(literal("dungeon")
									.then(literal("start").executes(ctx -> {
										com.wildrpg.dungeon.DungeonService.enter(ctx.getSource().getPlayerOrException());
										return 1;
									}))
									.then(literal("clear").executes(ctx -> {
										com.wildrpg.dungeon.DungeonService.forceClear(ctx.getSource().getPlayerOrException());
										return 1;
									})))
							.then(literal("elite").then(argument("mob", StringArgumentType.word())
									.then(argument("trait", StringArgumentType.word()).executes(WildRpgCommands::elite))))
							.then(literal("unequipall").executes(ctx -> {
								ServerPlayer p = ctx.getSource().getPlayerOrException();
								for (String tab : com.wildrpg.collection.Collectibles.TABS) {
									com.wildrpg.collection.CollectionService.unequip(p, tab);
								}
								return 1;
							}))
							.then(literal("unlockall").executes(ctx -> {
								ServerPlayer p = ctx.getSource().getPlayerOrException();
								for (com.wildrpg.collection.Collectibles.Entry e : com.wildrpg.collection.Collectibles.ALL) {
									com.wildrpg.collection.CollectionService.unlock(p, e.id());
								}
								return 1;
							}))
							.then(literal("newquests").executes(ctx -> {
								ServerPlayer p = ctx.getSource().getPlayerOrException();
								RpgState.set(p, RpgState.get(p).withQuests(java.util.List.of(), -1, false));
								QuestService.ensureToday(p);
								return 1;
							}))
							.then(literal("shop").executes(ctx -> {
								ShopService.open(ctx.getSource().getPlayerOrException());
								return 1;
							}))
							.then(literal("forge").executes(ctx -> {
								ForgeService.open(ctx.getSource().getPlayerOrException());
								return 1;
							})));
			dispatcher.register(root);
			// /lobby : 로비 ↔ 원래 자리 (치트 없이 누구나)
			dispatcher.register(literal("lobby").executes(WildRpgCommands::lobby));
		});
	}

	private static int lobby(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
		LobbyManager.toggle(ctx.getSource().getPlayerOrException());
		return 1;
	}

	/** /rpg admin elite <몹 id> <fire|frost|thorns|vampire|swift> : 바라보는 방향 3칸 앞에 정예 몹 소환. */
	private static int elite(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
		ServerPlayer p = ctx.getSource().getPlayerOrException();
		EliteMobs.Trait trait = EliteMobs.Trait.byId(StringArgumentType.getString(ctx, "trait"));
		Identifier id = Identifier.tryParse(StringArgumentType.getString(ctx, "mob"));
		EntityType<?> type = id == null ? null : BuiltInRegistries.ENTITY_TYPE.getOptional(id).orElse(null);
		if (trait == null || type == null) {
			ctx.getSource().sendFailure(Component.literal("/rpg admin elite <zombie|skeleton|...> <fire|frost|thorns|vampire|swift>"));
			return 0;
		}
		Vec3 at = p.position().add(p.getLookAngle().multiply(3, 0, 3));
		if (type.spawn(p.level(), BlockPos.containing(at), EntitySpawnReason.COMMAND) instanceof Mob mob) {
			EliteMobs.makeElite(mob, trait);
			return 1;
		}
		ctx.getSource().sendFailure(Component.literal("not a mob: " + id));
		return 0;
	}

	private static boolean isTester(CommandSourceStack source) {
		ServerPlayer player = source.getPlayer();
		return player == null || player.isCreative();
	}

	private static int info(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
		ServerPlayer p = ctx.getSource().getPlayerOrException();
		PlayerRpgData d = RpgState.get(p);
		ctx.getSource().sendSuccess(() -> Component.translatable("message.wildrpg.info", d.coins(), d.adventureLevel(),
				d.adventureXp(), PlayerRpgData.xpToNext(d.adventureLevel())), false);
		return 1;
	}
}
