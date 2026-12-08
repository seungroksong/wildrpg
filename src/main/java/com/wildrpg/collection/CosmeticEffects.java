package com.wildrpg.collection;

import com.wildrpg.collection.Collectibles.Entry;
import com.wildrpg.data.CollectionData;
import com.wildrpg.registry.ModAttachments;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * 꾸미기 연출 (기획서 12절). 능력치 없음.
 * 머리·얼굴·등·허리는 입은 id 를 WORN 으로 모든 클라이언트에 보내 복셀 모델로 그리고(클라이언트 CosmeticLayer), 파티클은 곁들임.
 * shortcut: 무기 스킨은 아직 타격 파티클로만 보입니다.
 */
public final class CosmeticEffects {
	private static final ParticleOptions SET_A = new DustParticleOptions(0x9B4DFF, 1.2F);
	private static final ParticleOptions SET_B = new DustParticleOptions(0x2BD9C9, 1.2F);

	private CosmeticEffects() {
	}

	public static void tick(MinecraftServer server) {
		int tick = server.getTickCount();
		for (ServerPlayer p : server.getPlayerList().getPlayers()) {
			if (p.isSpectator() || p.isInvisible()) {
				continue;
			}
			CollectionData d = CollectionService.get(p);
			if (tick % 10 == 0) {
				syncWorn(p, d);
			}
			if (d.equipped().isEmpty()) {
				continue;
			}
			ServerLevel level = (ServerLevel) p.level();
			boolean moving = p.getDeltaMovement().horizontalDistanceSqr() > 0.002;
			float yaw = p.getYRot() * Mth.DEG_TO_RAD;
			Vec3 back = new Vec3(Mth.sin(yaw) * 0.35, 0, -Mth.cos(yaw) * 0.35);
			Vec3 front = back.scale(-1);

			Entry aura = entry(d, "aura");
			if (aura != null && tick % 4 == 0) {
				if (aura.id().equals("hunter_constellation")) {
					// 등 뒤에 천천히 도는 황금 룬 12개
					for (int i = 0; i < 12; i++) {
						double a = tick * 0.03 + i * Math.PI / 6;
						Vec3 at = p.position().add(back.scale(1.6)).add(Math.cos(a) * 0.9 * Mth.cos(yaw), 1.4 + Math.sin(a) * 0.9, Math.cos(a) * 0.9 * Mth.sin(yaw));
						level.sendParticles(aura.fx(), at.x, at.y, at.z, 1, 0, 0, 0, 0);
					}
				} else {
					double a = tick * 0.15;
					level.sendParticles(aura.fx(), p.getX() + Math.cos(a) * 0.8, p.getY() + 0.3 + (tick % 40) / 25.0, p.getZ() + Math.sin(a) * 0.8, 1, 0.05, 0.05, 0.05, 0);
					level.sendParticles(aura.fx(), p.getX(), p.getY() + 1, p.getZ(), 1, 0.5, 0.7, 0.5, 0);
				}
			}
			Entry foot = entry(d, "foot");
			if (foot != null && moving && p.onGround() && tick % 3 == 0) {
				level.sendParticles(foot.fx(), p.getX(), p.getY() + 0.05, p.getZ(), 2, 0.15, 0, 0.15, 0.01);
			}
			Entry head = entry(d, "head");
			if (head != null && tick % 10 == 0) {
				level.sendParticles(head.fx(), p.getX(), p.getY() + p.getBbHeight() + 0.25, p.getZ(), 1, 0.15, 0.03, 0.15, 0);
			}
			Entry face = entry(d, "face");
			if (face != null && tick % 20 == 0) {
				Vec3 at = p.getEyePosition().add(front.scale(0.9));
				level.sendParticles(face.fx(), at.x, at.y, at.z, 1, 0.05, 0.02, 0.05, 0);
			}
			Entry backItem = entry(d, "back");
			if (backItem != null && tick % (p.onGround() ? 12 : 3) == 0) {
				// 은은한 잔상: 날개 끝 양쪽에서 한 알씩 (공중이면 펼친 날개 끝 = 더 넓고 높게)
				double w = p.onGround() ? 0.6 : 1.2;
				double h = p.onGround() ? 1.2 : 1.8;
				for (int side = -1; side <= 1; side += 2) {
					Vec3 at = p.position().add(back.scale(1.2)).add(side * w * Mth.cos(yaw), h, side * w * Mth.sin(yaw));
					level.sendParticles(backItem.fx(), at.x, at.y, at.z, 1, 0.05, 0.05, 0.05, 0);
				}
			}
			Entry waist = entry(d, "waist");
			if (waist != null && tick % 12 == 0) {
				Vec3 at = p.position().add(back.scale(1.2)).add(0, 0.8, 0);
				level.sendParticles(waist.fx(), at.x, at.y, at.z, 1, 0.05, 0.05, 0.05, 0);
			}
			// 스컬크 월식 세트: 월식관 + 공허 균열 대낫 + 공허의 그림자불 → 이동 잔상
			if (moving && tick % 2 == 0 && is(d, "head", "sculk_eclipse") && is(d, "weapon", "void_scythe") && is(d, "aura", "void_flame")) {
				level.sendParticles(tick % 4 == 0 ? SET_A : SET_B, p.getX(), p.getY() + 1, p.getZ(), 3, 0.3, 0.6, 0.3, 0);
			}
			if (tick % 1200 == 0 && d.equipped("title") != null) {
				CollectionService.refreshTitle(p);
			}
		}
	}

	/** 무기 스킨: 내가 때린 대상에 테마 연출. */
	public static void onHit(LivingEntity victim, DamageSource source) {
		if (!(source.getEntity() instanceof ServerPlayer p) || !(victim.level() instanceof ServerLevel level)) {
			return;
		}
		Entry w = entry(CollectionService.get(p), "weapon");
		if (w != null) {
			level.sendParticles(w.fx(), victim.getX(), victim.getY() + victim.getBbHeight() * 0.6, victim.getZ(), 10, 0.4, 0.3, 0.4, 0.05);
		}
	}

	private static final String[] WORN_TABS = {"head", "face", "back", "waist"};

	private static void syncWorn(ServerPlayer p, CollectionData d) {
		java.util.List<String> worn = new java.util.ArrayList<>();
		for (String tab : WORN_TABS) {
			String id = d.equipped(tab);
			if (id != null) {
				worn.add(id);
			}
		}
		if (!worn.equals(p.getAttachedOrElse(ModAttachments.WORN, java.util.List.of()))) {
			p.setAttached(ModAttachments.WORN, java.util.List.copyOf(worn));
		}
	}

	private static boolean is(CollectionData d, String tab, String id) {
		return id.equals(d.equipped(tab));
	}

	private static Entry entry(CollectionData d, String tab) {
		String id = d.equipped(tab);
		return id == null ? null : Collectibles.find(id).orElse(null);
	}
}
