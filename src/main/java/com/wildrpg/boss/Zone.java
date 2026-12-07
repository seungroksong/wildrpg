package com.wildrpg.boss;

import java.util.List;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

/** 예고 범위 모양. 판정은 수평 거리 + 높이 차 3칸 이내. */
abstract class Zone {
	final Vec3 center;

	Zone(Vec3 center) {
		this.center = center;
	}

	static Zone circle(Vec3 c, double r) {
		return new Circle(c, r);
	}

	static Zone line(Vec3 from, Vec3 dir, double len, double halfWidth) {
		return new Line(from, dir, len, halfWidth);
	}

	abstract boolean contains(Vec3 p);

	abstract void draw(ServerLevel level, ParticleOptions particle);

	abstract void impact(ServerLevel level, ParticleOptions particle);

	Zone movedTo(Vec3 c) {
		return this;
	}

	static boolean sameHeight(Vec3 a, Vec3 b) {
		return Math.abs(a.y - b.y) < 3.0;
	}

	static final class Circle extends Zone {
		final double r;

		Circle(Vec3 c, double r) {
			super(c);
			this.r = r;
		}

		@Override
		boolean contains(Vec3 p) {
			double dx = p.x - center.x;
			double dz = p.z - center.z;
			return dx * dx + dz * dz <= r * r && sameHeight(p, center);
		}

		@Override
		void draw(ServerLevel level, ParticleOptions particle) {
			int n = Math.max(10, (int) (r * 7));
			for (int i = 0; i < n; i++) {
				double a = i * Math.PI * 2 / n;
				level.sendParticles(particle, center.x + Math.cos(a) * r, center.y + 0.15, center.z + Math.sin(a) * r, 1, 0, 0, 0, 0);
			}
			level.sendParticles(particle, center.x, center.y + 0.15, center.z, (int) (r * 2), r * 0.5, 0, r * 0.5, 0);
		}

		@Override
		void impact(ServerLevel level, ParticleOptions particle) {
			level.sendParticles(particle, center.x, center.y + 0.5, center.z, (int) (r * 8), r * 0.5, 0.4, r * 0.5, 0.05);
			level.sendParticles(ParticleTypes.EXPLOSION, center.x, center.y + 0.5, center.z, 1, 0, 0, 0, 0);
		}

		@Override
		Zone movedTo(Vec3 c) {
			return new Circle(c, r);
		}
	}

	static final class Line extends Zone {
		final Vec3 dir;
		final double len;
		final double half;

		Line(Vec3 from, Vec3 dir, double len, double half) {
			super(from);
			this.dir = dir;
			this.len = len;
			this.half = half;
		}

		@Override
		boolean contains(Vec3 p) {
			Vec3 d = new Vec3(p.x - center.x, 0, p.z - center.z);
			double along = d.dot(dir);
			double side = Math.abs(d.x * dir.z - d.z * dir.x);
			return along >= -0.5 && along <= len && side <= half && sameHeight(p, center);
		}

		@Override
		void draw(ServerLevel level, ParticleOptions particle) {
			Vec3 perp = new Vec3(-dir.z, 0, dir.x);
			for (double t = 0; t <= len; t += 0.8) {
				Vec3 m = center.add(dir.scale(t));
				level.sendParticles(particle, m.x + perp.x * half, m.y + 0.15, m.z + perp.z * half, 1, 0, 0, 0, 0);
				level.sendParticles(particle, m.x - perp.x * half, m.y + 0.15, m.z - perp.z * half, 1, 0, 0, 0, 0);
				if (((int) (t / 0.8)) % 3 == 0) {
					level.sendParticles(particle, m.x, m.y + 0.15, m.z, 1, half * 0.4, 0, half * 0.4, 0);
				}
			}
		}

		@Override
		void impact(ServerLevel level, ParticleOptions particle) {
			for (double t = 0; t <= len; t += 1.5) {
				Vec3 m = center.add(dir.scale(t));
				level.sendParticles(particle, m.x, m.y + 0.5, m.z, 3, half * 0.4, 0.3, half * 0.4, 0.03);
			}
		}
	}

	/** 즉사기: 안전 원(초록 기둥)만 그립니다. 판정은 BossBrain 에서. */
	static final class Safe extends Zone {
		private static final DustParticleOptions GREEN = new DustParticleOptions(0x3DFF6A, 2.0F);
		final List<Vec3> safe;
		final double r;

		Safe(List<Vec3> safe, double r, Vec3 boss) {
			super(boss);
			this.safe = safe;
			this.r = r;
		}

		@Override
		boolean contains(Vec3 p) {
			return false;
		}

		@Override
		void draw(ServerLevel level, ParticleOptions particle) {
			for (Vec3 s : safe) {
				new Circle(s, r).draw(level, GREEN);
				level.sendParticles(GREEN, s.x, s.y + 2, s.z, 12, 0.15, 2.0, 0.15, 0);
				level.sendParticles(ParticleTypes.HAPPY_VILLAGER, s.x, s.y + 1, s.z, 2, r * 0.4, 0.5, r * 0.4, 0);
			}
			// 보스 주변은 붉게
			level.sendParticles(new DustParticleOptions(0xFF2A2A, 2.0F), center.x, center.y + 1, center.z, 20, 6, 1, 6, 0);
		}

		@Override
		void impact(ServerLevel level, ParticleOptions particle) {
		}
	}
}
