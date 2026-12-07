package com.wildrpg.skill;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.wildrpg.WildRpgMod;
import com.wildrpg.data.SkillData;
import com.wildrpg.economy.RpgState;
import com.wildrpg.network.ModNetworking;
import com.wildrpg.registry.ModAttachments;
import com.wildrpg.registry.ModSounds;
import com.wildrpg.skill.SkillTree.Skill;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** 스킬 배우기·초기화와 효과 적용 (기획서 8절). */
public final class SkillService {
	private static final Map<UUID, Long> SHOCKWAVE_COOLDOWN = new HashMap<>();

	private SkillService() {
	}

	public static SkillData get(ServerPlayer player) {
		return player.getAttachedOrCreate(ModAttachments.SKILLS);
	}

	public static int rank(ServerPlayer player, String id) {
		return get(player).rank(id);
	}

	public static int available(ServerPlayer player) {
		return SkillData.totalPoints(RpgState.get(player).adventureLevel()) - get(player).spent();
	}

	// ---------- 화면 ----------

	public static void open(ServerPlayer player) {
		SkillData data = get(player);
		JsonObject root = new JsonObject();
		root.addProperty("points", available(player));
		root.addProperty("level", RpgState.get(player).adventureLevel());
		JsonArray list = new JsonArray();
		for (Skill s : SkillTree.SKILLS) {
			JsonObject o = new JsonObject();
			o.addProperty("id", s.id());
			o.addProperty("branch", s.branch());
			o.addProperty("rank", data.rank(s.id()));
			o.addProperty("max", s.maxRank());
			o.addProperty("required", s.required());
			o.addProperty("ultimate", s.ultimate());
			o.addProperty("branch_points", data.spentIn(s.branch()));
			o.addProperty("can_learn", canLearn(player, data, s));
			list.add(o);
		}
		root.add("skills", list);
		ModNetworking.openScreen(player, "skills", root.toString());
	}

	private static boolean canLearn(ServerPlayer player, SkillData data, Skill s) {
		return data.rank(s.id()) < s.maxRank() && data.spentIn(s.branch()) >= s.required() && available(player) > 0;
	}

	public static void learn(ServerPlayer player, String id) {
		Optional<Skill> found = SkillTree.find(id);
		if (found.isEmpty()) {
			return;
		}
		Skill s = found.get();
		SkillData data = get(player);
		if (!canLearn(player, data, s)) {
			RpgState.playSound(player, ModSounds.UI_LOCKED_DENY, 0.8F, 1.0F);
			open(player);
			return;
		}
		player.setAttached(ModAttachments.SKILLS, data.withRank(id, data.rank(id) + 1));
		applyAttributes(player);
		RpgState.playSound(player, ModSounds.QUEST_COMPLETE, 0.7F, 1.6F);
		if (s.ultimate()) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.skill_ultimate", Component.translatable(s.nameKey()))
					.withStyle(ChatFormatting.LIGHT_PURPLE));
		}
		open(player);
	}

	/** 상점 "스킬 초기화" 서비스. 투자한 포인트가 없으면 false (코인 차감 안 함). */
	public static boolean hasSpent(ServerPlayer player) {
		return get(player).spent() > 0;
	}

	public static void reset(ServerPlayer player) {
		player.setAttached(ModAttachments.SKILLS, SkillData.EMPTY);
		applyAttributes(player);
		player.sendSystemMessage(Component.translatable("message.wildrpg.skill_reset").withStyle(ChatFormatting.GOLD));
	}

	// ---------- 속성 (접속·리스폰·스킬 변경 때 다시 계산) ----------

	public static void applyAttributes(ServerPlayer player) {
		SkillData d = get(player);
		set(player, Attributes.MAX_HEALTH, "vitality", 2.0 * d.rank("vitality"), AttributeModifier.Operation.ADD_VALUE);
		set(player, Attributes.ATTACK_DAMAGE, "might", 0.05 * d.rank("might"), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
		set(player, Attributes.ARMOR, "iron_skin", 1.0 * d.rank("iron_skin"), AttributeModifier.Operation.ADD_VALUE);
		set(player, Attributes.BLOCK_BREAK_SPEED, "haste", 0.10 * d.rank("haste"), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
		set(player, Attributes.MOVEMENT_SPEED, "swift", 0.05 * d.rank("swift"), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
		set(player, Attributes.FALL_DAMAGE_MULTIPLIER, "feather_fall", -0.25 * d.rank("feather_fall"), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
		set(player, Attributes.MAX_HEALTH, "spore_heart", player.getAttachedOrElse(ModAttachments.SPORE_HEART, false) ? 4.0 : 0,
				AttributeModifier.Operation.ADD_VALUE);
		boolean stride = d.rank("wind_stride") > 0;
		set(player, Attributes.STEP_HEIGHT, "wind_stride", stride ? 0.5 : 0, AttributeModifier.Operation.ADD_VALUE);
		set(player, Attributes.JUMP_STRENGTH, "wind_stride_jump", stride ? 0.1 : 0, AttributeModifier.Operation.ADD_VALUE);
		if (player.getHealth() > player.getMaxHealth()) {
			player.setHealth(player.getMaxHealth());
		}
	}

	private static void set(ServerPlayer player, Holder<Attribute> attribute, String skill, double value, AttributeModifier.Operation op) {
		AttributeInstance inst = player.getAttribute(attribute);
		if (inst == null) {
			return;
		}
		Identifier id = WildRpgMod.id("skill/" + skill);
		if (value == 0) {
			inst.removeModifier(id);
		} else {
			inst.addOrUpdateTransientModifier(new AttributeModifier(id, value, op));
		}
	}

	/** 거신의 포자 심장: 최대 체력 +2칸, 한 사람당 한 번. */
	public static boolean useSporeHeart(ServerPlayer player) {
		if (player.getAttachedOrElse(ModAttachments.SPORE_HEART, false)) {
			player.sendSystemMessage(Component.translatable("message.wildrpg.spore_heart_used").withStyle(ChatFormatting.GRAY));
			return false;
		}
		player.setAttached(ModAttachments.SPORE_HEART, true);
		applyAttributes(player);
		player.heal(4);
		player.sendSystemMessage(Component.translatable("message.wildrpg.spore_heart").withStyle(ChatFormatting.GREEN));
		return true;
	}

	// ---------- 이벤트에서 부르는 효과 ----------

	/** 사냥꾼: 몹 코인 +10%/단계. 광부: 광석 코인 +25%/단계. */
	public static long mobCoins(ServerPlayer player, long coins) {
		return Math.round(coins * (1 + 0.10 * rank(player, "bounty")));
	}

	public static long oreCoins(ServerPlayer player, long coins) {
		return Math.round(coins * (1 + 0.25 * rank(player, "prospector")));
	}

	/** 광부: 광석을 캤을 때 10%/단계 확률로 한 번 더 떨어뜨림. */
	public static void onOreBroken(ServerPlayer player, BlockPos pos, BlockState state) {
		int r = rank(player, "double_ore");
		if (r > 0 && player.getRandom().nextFloat() < 0.10F * r) {
			Block.dropResources(state, player.level(), pos, null, player, player.getMainHandItem());
		}
	}

	/** 사냥꾼: 쏜 화살 피해 +5%/단계, 화살 회수 15%/단계. 화살이 처음 월드에 들어올 때 한 번. */
	public static void onArrowSpawn(AbstractArrow arrow) {
		if (!(arrow.getOwner() instanceof ServerPlayer player) || arrow.tickCount > 0) {
			return;
		}
		int archery = rank(player, "archery");
		if (archery > 0) {
			// shortcut: 바닐라 화살 기본 피해 2.0 기준. 다른 모드 화살의 기본값은 모름 — 필요해지면 mixin 으로 원래 값을 읽을 것.
			arrow.setBaseDamage(2.0 * (1 + 0.05 * archery));
		}
		int recovery = rank(player, "recovery");
		if (recovery > 0 && arrow.pickup == AbstractArrow.Pickup.ALLOWED
				&& player.getRandom().nextFloat() < 0.15F * recovery) {
			player.getInventory().add(arrow.getPickupItemStackOrigin().copyWithCount(1));
		}
	}

	/** 피해를 받은 뒤: 전사 궁극(방패 막기 충격파), 사냥꾼 궁극(화살 맞은 적 표식). */
	public static void afterDamage(LivingEntity victim, DamageSource source, boolean blocked) {
		if (victim instanceof ServerPlayer player && blocked && rank(player, "shockwave") > 0) {
			shockwave(player);
		}
		if (source.getDirectEntity() instanceof AbstractArrow && source.getEntity() instanceof ServerPlayer shooter
				&& rank(shooter, "hunters_mark") > 0 && victim != shooter) {
			victim.addEffect(new MobEffectInstance(MobEffects.GLOWING, 100, 0));
			victim.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1));
		}
	}

	private static void shockwave(ServerPlayer player) {
		long now = player.level().getGameTime();
		Long last = SHOCKWAVE_COOLDOWN.get(player.getUUID());
		if (last != null && now - last < 40) {
			return;
		}
		SHOCKWAVE_COOLDOWN.put(player.getUUID(), now);
		ServerLevel level = (ServerLevel) player.level();
		for (Entity e : level.getEntities(player, player.getBoundingBox().inflate(4.0))) {
			if (e instanceof LivingEntity target && e instanceof Enemy) {
				target.hurtServer(level, player.damageSources().playerAttack(player), 4.0F);
				double dx = target.getX() - player.getX();
				double dz = target.getZ() - player.getZ();
				double len = Math.max(0.1, Math.sqrt(dx * dx + dz * dz));
				target.push(dx / len * 1.2, 0.35, dz / len * 1.2);
			}
		}
		RpgState.playSound(player, ModSounds.FORGE_SUCCESS, 0.6F, 0.6F);
	}

	/** 1초마다: 광부 궁극(지하 야간 투시). 30초마다: 탐험가 든든함(포화 회복). */
	public static void tick(ServerPlayer player, int serverTick) {
		if (serverTick % 20 == 0 && rank(player, "deep_sight") > 0 && player.level().dimension() == Level.OVERWORLD
				&& player.getY() < 50 && !player.level().canSeeSky(player.blockPosition())) {
			player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 300, 0, true, false, true));
		}
		int hearty = rank(player, "hearty");
		if (hearty > 0 && serverTick % 600 == 0) {
			var food = player.getFoodData();
			food.setSaturation(Math.min(food.getFoodLevel(), food.getSaturationLevel() + hearty));
		}
	}
}
