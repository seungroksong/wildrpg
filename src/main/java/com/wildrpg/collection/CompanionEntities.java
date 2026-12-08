package com.wildrpg.collection;

import com.wildrpg.WildRpgMod;
import java.util.Set;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.equine.AbstractHorse;
import net.minecraft.world.entity.animal.equine.Horse;
import net.minecraft.world.entity.animal.happyghast.HappyGhast;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/**
 * 복셀 모델로 그리는 탈것·펫 엔티티. 어떤 모델인지는 동기화되는 문자열(model)로 정하고, 클라이언트가 그 이름의 복셀 모델을 그림.
 * 모델 이름은 Model 태그로도 저장돼서 /summon ... {Model:"dire_wolf"} 로 세울 수 있음. 저장되지 않는 임시 엔티티라 (불러오면 WildRpgEvents 가 치움) 종류가 늘어도 저장 호환 걱정 없음.
 */
public final class CompanionEntities {
	/** 복셀 모델이 나온 탈것·펫. 여기 없는 건 아직 바닐라 몹으로 보임. */
	public static final Set<String> MODELLED = Set.of("void_wyvern", "storm_griffon", "dire_wolf", "flame_horse", "frost_deer", "golem_chariot",
			"cloud_sheep", "king_snail", "chubby_frog", "bee_bear", "penguin_sled", "spore_buddy", "shadow_crow", "fire_fox", "brass_drone",
			"baby_wyvern", "fluffy_bunny", "baby_whale", "star_jellyfish", "chatty_parrot");

	public static EntityType<FlyingMount> FLYING_MOUNT;
	public static EntityType<GroundMount> GROUND_MOUNT;
	public static EntityType<Pet> PET;

	private CompanionEntities() {
	}

	public static void init() {
		FLYING_MOUNT = reg("flying_mount", EntityType.Builder.of(FlyingMount::new, MobCategory.CREATURE).sized(3.0F, 2.4F)
				.passengerAttachments(new Vec3(0, 2.0, 0.05)).clientTrackingRange(10));
		FabricDefaultAttributeRegistry.register(FLYING_MOUNT, HappyGhast.createAttributes());
		GROUND_MOUNT = reg("ground_mount", EntityType.Builder.of(GroundMount::new, MobCategory.CREATURE).sized(1.4F, 1.6F)
				.passengerAttachments(1.35F).clientTrackingRange(10));
		FabricDefaultAttributeRegistry.register(GROUND_MOUNT, AbstractHorse.createBaseHorseAttributes());
		PET = reg("pet", EntityType.Builder.of(Pet::new, MobCategory.CREATURE).sized(0.6F, 1.0F).clientTrackingRange(10));
		FabricDefaultAttributeRegistry.register(PET, Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 20).add(Attributes.MOVEMENT_SPEED, 0.25));
	}

	private static <T extends Mob> EntityType<T> reg(String id, EntityType.Builder<T> builder) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, WildRpgMod.id(id));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key, builder.build(key));
	}

	/** 복셀 모델 이름을 가진 엔티티. */
	public interface Modelled {
		String model();

		void setModel(String id);
	}

	/** 날개 달린 탈것: 해피 가스트의 비행·조종을 그대로 쓰고 모양만 바꿈. */
	public static class FlyingMount extends HappyGhast implements Modelled {
		private static final EntityDataAccessor<String> MODEL = SynchedEntityData.defineId(FlyingMount.class, EntityDataSerializers.STRING);

		public FlyingMount(EntityType<? extends HappyGhast> type, Level level) {
			super(type, level);
		}

		@Override
		protected void defineSynchedData(SynchedEntityData.Builder b) {
			super.defineSynchedData(b);
			b.define(MODEL, "");
		}

		@Override
		public String model() {
			return entityData.get(MODEL);
		}

		@Override
		public void setModel(String id) {
			entityData.set(MODEL, id);
		}

		@Override
		public void addAdditionalSaveData(ValueOutput out) {
			super.addAdditionalSaveData(out);
			out.putString("Model", model());
		}

		@Override
		public void readAdditionalSaveData(ValueInput in) {
			super.readAdditionalSaveData(in);
			setModel(in.getStringOr("Model", ""));
		}
	}

	/** 땅 탈것: 말의 조종·점프를 그대로 쓰고 모양만 바꿈. */
	public static class GroundMount extends Horse implements Modelled {
		private static final EntityDataAccessor<String> MODEL = SynchedEntityData.defineId(GroundMount.class, EntityDataSerializers.STRING);

		public GroundMount(EntityType<? extends Horse> type, Level level) {
			super(type, level);
		}

		@Override
		protected void defineSynchedData(SynchedEntityData.Builder b) {
			super.defineSynchedData(b);
			b.define(MODEL, "");
		}

		@Override
		public String model() {
			return entityData.get(MODEL);
		}

		@Override
		public void setModel(String id) {
			entityData.set(MODEL, id);
		}

		@Override
		public void addAdditionalSaveData(ValueOutput out) {
			super.addAdditionalSaveData(out);
			out.putString("Model", model());
		}

		@Override
		public void readAdditionalSaveData(ValueInput in) {
			super.readAdditionalSaveData(in);
			setModel(in.getStringOr("Model", ""));
		}
	}

	/** 펫: AI 없이 PetService 가 주인 옆으로 옮겨 줌. */
	public static class Pet extends PathfinderMob implements Modelled {
		private static final EntityDataAccessor<String> MODEL = SynchedEntityData.defineId(Pet.class, EntityDataSerializers.STRING);

		public Pet(EntityType<? extends PathfinderMob> type, Level level) {
			super(type, level);
		}

		@Override
		protected void defineSynchedData(SynchedEntityData.Builder b) {
			super.defineSynchedData(b);
			b.define(MODEL, "");
		}

		@Override
		public String model() {
			return entityData.get(MODEL);
		}

		@Override
		public void setModel(String id) {
			entityData.set(MODEL, id);
		}

		@Override
		public void addAdditionalSaveData(ValueOutput out) {
			super.addAdditionalSaveData(out);
			out.putString("Model", model());
		}

		@Override
		public void readAdditionalSaveData(ValueInput in) {
			super.readAdditionalSaveData(in);
			setModel(in.getStringOr("Model", ""));
		}
	}
}
