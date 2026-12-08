package com.wildrpg.boss;

import com.wildrpg.WildRpgMod;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;

/** 보스 엔티티 타입 등록. 타입마다 BossDef 하나. */
public final class BossRegistry {
	public static final Map<String, EntityType<? extends Mob>> TYPES = new LinkedHashMap<>();
	private static final Map<EntityType<?>, BossDef> DEFS = new HashMap<>();

	private BossRegistry() {
	}

	public static BossDef defOf(EntityType<?> type) {
		return DEFS.get(type);
	}

	public static void init() {
		for (BossDef def : BossDefs.ALL) {
			EntityType<? extends Mob> type = switch (def.base()) {
				case GOLEM -> reg(def, EntityType.Builder.of(BossGolem::new, MobCategory.MONSTER).sized(1.4F, 2.7F), BossGolem.attributes());
				case EVOKER -> reg(def, EntityType.Builder.of(BossEvoker::new, MobCategory.MONSTER).sized(0.6F, 1.95F), BossEvoker.attributes());
				case SPIDER -> reg(def, EntityType.Builder.of(BossSpider::new, MobCategory.MONSTER).sized(1.4F, 0.9F), BossSpider.attributes());
				case WITHER_SKELETON -> reg(def, EntityType.Builder.of(BossWitherSkeleton::new, MobCategory.MONSTER).sized(0.7F, 2.4F).fireImmune(), BossWitherSkeleton.attributes());
				case WITCH -> reg(def, EntityType.Builder.of(BossWitch::new, MobCategory.MONSTER).sized(0.6F, 1.95F), BossWitch.attributes());
				case HUSK -> reg(def, EntityType.Builder.of(BossHusk::new, MobCategory.MONSTER).sized(0.6F, 1.95F), BossHusk.attributes());
				// 크라켄의 1.4배 크기 적용 후 맨틀 높이 3.92블록, 단안 높이 1.33블록.
				case ELDER_GUARDIAN -> reg(def, EntityType.Builder.of(BossElderGuardian::new, MobCategory.MONSTER)
						.sized(1.9975F, 2.8F).eyeHeight(0.95F), BossElderGuardian.attributes());
				case VEX -> reg(def, EntityType.Builder.of(BossVex::new, MobCategory.MONSTER).sized(0.4F, 0.8F).fireImmune(), BossVex.attributes());
				case SKELETON -> reg(def, EntityType.Builder.of(BossSkeleton::new, MobCategory.MONSTER).sized(0.6F, 1.99F), BossSkeleton.attributes());
				case VINDICATOR -> reg(def, EntityType.Builder.of(BossVindicator::new, MobCategory.MONSTER).sized(0.6F, 1.95F), BossVindicator.attributes());
				case STRAY -> reg(def, EntityType.Builder.of(BossStray::new, MobCategory.MONSTER).sized(0.6F, 1.99F), BossStray.attributes());
			};
			TYPES.put(def.id(), type);
		}
	}

	private static <T extends Mob> EntityType<T> reg(BossDef def, EntityType.Builder<T> builder, AttributeSupplier.Builder attrs) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, WildRpgMod.id(def.id()));
		EntityType<T> type = Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				builder.clientTrackingRange(10).build(key));
		DEFS.put(type, def);
		attrs.add(Attributes.MAX_HEALTH, def.hp())
				.add(Attributes.ARMOR, def.armor())
				.add(Attributes.MOVEMENT_SPEED, def.speed())
				.add(Attributes.ATTACK_DAMAGE, def.power() * 0.8)
				.add(Attributes.FOLLOW_RANGE, 40)
				.add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
				.add(Attributes.SCALE, def.scale());
		FabricDefaultAttributeRegistry.register(type, attrs);
		return type;
	}
}
