package com.wildrpg.client.voxel;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.util.Mth;

/**
 * tools/models 가 만든 JSON (assets/wildrpg/voxel/&lt;id&gt;.json) 으로 뼈대를 짓고, 뼈 이름 규칙으로 움직임:
 * head(시선) · leg_l/r, leg_fl/fr/bl/br(걷기) · arm_l/r(팔 흔들기·공격) · wing_l/r(+_tip)(날갯짓) · tail0..(꼬리) · jaw · body(숨쉬기) · cap · core(맥동) · leg_[lr]N(여러 다리) · tentacleI_J · orbit(회전) · cape · crown · lantern · cwing_l/r(_tip)(등 날개 펼침·접힘) · armor*(갑옷 입으면 보임) · wheel_*(구르기).
 */
public final class VoxelModel extends EntityModel<VoxelRenderState> {
	private final List<ModelPart> legsA = new ArrayList<>();
	private final List<ModelPart> legsB = new ArrayList<>();
	private final List<ModelPart> tail = new ArrayList<>();
	/** 거미·전갈 다리 leg_l0, leg_r1 … : 번호·좌우가 엇갈리게 앞뒤로 휘두름. */
	private final Map<ModelPart, Float> spiderLegs = new java.util.HashMap<>();
	/** 촉수 tentacle{i}_{j}: 위상 i, 마디 j. */
	private final Map<ModelPart, float[]> tentacles = new java.util.HashMap<>();
	private final Map<String, ModelPart> parts;
	/** armor* 뼈: 갑옷 입었을 때만 보임. wheel_* 뼈: 걸음에 맞춰 굴러감. */
	private final List<ModelPart> armor = new ArrayList<>();
	private final List<ModelPart> wheels = new ArrayList<>();
	public final boolean glow;
	/** 모델 전체 크기 배율 (JSON 의 scale). */
	public final float scale;
	/** 꾸미기 모델이 플레이어 머리를 따라가는지 (JSON "attach":"head"), 아니면 몸통. */
	public final boolean onHead;
	/** 등 꾸미기인지 (JSON "attach":"back", 몸통을 따라감). 겉날개를 입으면 숨김. */
	public final boolean onBack;

	public boolean hasArmorPlates() {
		return !armor.isEmpty();
	}

	private VoxelModel(ModelPart root, Map<String, ModelPart> parts, boolean glow, float scale, String attach) {
		super(root, RenderTypes::entityCutout);
		this.parts = parts;
		this.glow = glow;
		this.scale = scale;
		this.onHead = "head".equals(attach);
		this.onBack = "back".equals(attach);
		for (Map.Entry<String, ModelPart> e : parts.entrySet()) {
			String n = e.getKey();
			if (n.startsWith("armor")) {
				armor.add(e.getValue());
			} else if (n.startsWith("wheel_")) {
				wheels.add(e.getValue());
			}
			// 대각선 다리끼리 같은 박자 (네발) / 왼·오른 반대 박자 (두발)
			if (n.equals("leg_r") || n.equals("leg_fl") || n.equals("leg_br")) {
				legsA.add(e.getValue());
			} else if (n.equals("leg_l") || n.equals("leg_fr") || n.equals("leg_bl")) {
				legsB.add(e.getValue());
			} else if (n.matches("leg_[lr][0-9]")) {
				spiderLegs.put(e.getValue(), ((n.charAt(5) - '0') + (n.charAt(4) == 'l' ? 1 : 0)) % 2 == 0 ? 1F : -1F);
			} else if (n.matches("tentacle[0-9]+_[0-9]+")) {
				String[] ij = n.substring(8).split("_");
				tentacles.put(e.getValue(), new float[] {Integer.parseInt(ij[0]), Integer.parseInt(ij[1])});
			}
		}
		for (int i = 0; parts.containsKey("tail" + i); i++) {
			tail.add(parts.get("tail" + i));
		}
	}

	/** 없으면 null. */
	static VoxelModel load(String id) {
		try (InputStream in = VoxelModel.class.getResourceAsStream("/assets/wildrpg/voxel/" + id + ".json")) {
			if (in == null) {
				return null;
			}
			JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
			MeshDefinition mesh = new MeshDefinition();
			Map<String, PartDefinition> defs = new HashMap<>();
			List<String> names = new ArrayList<>();
			for (JsonElement el : o.getAsJsonArray("bones")) {
				JsonObject b = el.getAsJsonObject();
				CubeListBuilder cubes = CubeListBuilder.create();
				for (JsonElement ce : b.getAsJsonArray("cubes")) {
					JsonArray c = ce.getAsJsonArray();
					cubes.texOffs(c.get(6).getAsInt(), c.get(7).getAsInt())
							.addBox(c.get(0).getAsFloat(), c.get(1).getAsFloat(), c.get(2).getAsFloat(), c.get(3).getAsFloat(), c.get(4).getAsFloat(), c.get(5).getAsFloat());
				}
				JsonArray p = b.getAsJsonArray("pivot");
				JsonArray r = b.getAsJsonArray("rot");
				String name = b.get("name").getAsString();
				PartDefinition parent = b.get("parent").isJsonNull() ? mesh.getRoot() : defs.get(b.get("parent").getAsString());
				defs.put(name, parent.addOrReplaceChild(name, cubes, PartPose.offsetAndRotation(p.get(0).getAsFloat(), p.get(1).getAsFloat(),
						p.get(2).getAsFloat(), r.get(0).getAsFloat(), r.get(1).getAsFloat(), r.get(2).getAsFloat())));
				names.add(name);
			}
			JsonArray tex = o.getAsJsonArray("texture");
			ModelPart root = LayerDefinition.create(mesh, tex.get(0).getAsInt(), tex.get(1).getAsInt()).bakeRoot();
			Map<String, ModelPart> parts = new HashMap<>();
			collect(root, names, parts);
			return new VoxelModel(root, parts, o.has("glow") && o.get("glow").getAsBoolean(), o.has("scale") ? o.get("scale").getAsFloat() : 1F,
					o.has("attach") ? o.get("attach").getAsString() : "");
		} catch (Exception e) {
			throw new IllegalStateException("복셀 모델을 못 읽음: " + id, e);
		}
	}

	private static void collect(ModelPart part, List<String> names, Map<String, ModelPart> out) {
		for (String n : names) {
			if (part.hasChild(n)) {
				ModelPart c = part.getChild(n);
				out.put(n, c);
				collect(c, names, out);
			}
		}
	}

	@Override
	public void setupAnim(VoxelRenderState s) {
		super.setupAnim(s);
		float t = s.ageInTicks;
		float pos = s.walkAnimationPos;
		float spd = Math.min(1F, s.walkAnimationSpeed);
		float walk = Mth.cos(pos * 0.6662F) * 1.0F * spd;
		for (ModelPart p : legsA) {
			p.xRot += walk;
		}
		for (ModelPart p : legsB) {
			p.xRot -= walk;
		}
		for (ModelPart p : armor) {
			p.visible = s.armored;
		}
		for (ModelPart p : wheels) {
			p.xRot -= pos * 0.8F;
		}
		ModelPart head = parts.get("head");
		if (head != null) {
			head.yRot += s.yRot * Mth.DEG_TO_RAD * 0.8F;
			head.xRot += s.xRot * Mth.DEG_TO_RAD * 0.6F;
		}
		float attack = s.attackTicks > 0 ? -2F + 1.5F * Mth.triangleWave(s.attackTicks, 10F) : 0F;
		arm("arm_r", -walk * 0.7F, attack);
		arm("arm_l", walk * 0.7F, attack);
		// 날갯짓: 빨리 날수록 크게. 끝 마디는 한 박자 늦게 따라옴
		float flap = 0.28F + 0.35F * spd;
		float beat = Mth.sin(t * (0.22F + 0.12F * spd));
		float lag = Mth.sin(t * (0.22F + 0.12F * spd) - 0.9F);
		wing("wing_l", -1, beat * flap, lag * flap * 0.8F);
		wing("wing_r", 1, beat * flap, lag * flap * 0.8F);
		for (int i = 0; i < tail.size(); i++) {
			tail.get(i).yRot += Mth.sin(t * 0.12F - i * 0.7F) * (0.08F + 0.05F * i);
			tail.get(i).xRot += Mth.sin(t * 0.09F - i * 0.5F) * 0.04F;
		}
		for (Map.Entry<ModelPart, Float> e : spiderLegs.entrySet()) {
			e.getKey().yRot += e.getValue() * (Mth.cos(pos * 0.9F) * 0.4F * spd);
		}
		for (Map.Entry<ModelPart, float[]> e : tentacles.entrySet()) {
			float i = e.getValue()[0];
			float j = e.getValue()[1];
			e.getKey().xRot += Mth.sin(t * 0.08F + i * 1.1F - j * 0.6F) * 0.12F;
			e.getKey().zRot += Mth.cos(t * 0.07F + i * 1.3F - j * 0.6F) * 0.12F;
		}
		ModelPart orbit = parts.get("orbit");
		if (orbit != null) {
			orbit.yRot += t * 0.05F;
		}
		ModelPart cape = parts.get("cape");
		if (cape != null) {
			cape.xRot += 0.08F + Mth.sin(t * 0.07F) * 0.05F + spd * 0.3F;
		}
		ModelPart crown = parts.get("crown");
		if (crown != null) {
			crown.y += Mth.sin(t * 0.1F) * 0.6F;
		}
		// 등 날개 꾸미기 cwing_l/r(+_tip): 완전 전개 모양으로 그려 두고, 접을 때 뿌리는 뒤로 젖히고 바깥 관절은 더 꺾음 (기획서 12-1)
		float fold = 1F - s.spread;
		// 펼침: 크게 내리치는 날갯짓 (끝 마디는 반 박자 늦게 휘어 채찍처럼), 접힘: 느린 숨쉬기
		float flapC = Mth.sin(t * 0.3F) * 0.42F * s.spread + Mth.sin(t * 0.08F) * 0.04F * fold;
		float flapT = Mth.sin(t * 0.3F - 1.1F) * 0.35F * s.spread + Mth.sin(t * 0.08F - 0.8F) * 0.05F * fold;
		for (int side = -1; side <= 1; side += 2) {
			String n = side > 0 ? "cwing_l" : "cwing_r";
			ModelPart w = parts.get(n);
			if (w != null) {
				w.yRot -= side * fold * 0.45F;
				w.zRot -= side * (flapC - fold * 0.25F + s.spread * 0.12F);
			}
			ModelPart tip = parts.get(n + "_tip");
			if (tip != null) {
				tip.yRot -= side * (fold * 0.8F - s.spread * 0.15F);
				tip.zRot -= side * flapT;
			}
		}
		ModelPart lantern = parts.get("lantern");
		if (lantern != null) {
			lantern.zRot += Mth.sin(t * 0.09F) * 0.1F;
		}
		ModelPart jaw = parts.get("jaw");
		if (jaw != null) {
			jaw.xRot += Math.max(0F, Mth.sin(t * 0.04F) - 0.7F) * 1.2F;
		}
		ModelPart body = parts.get("body");
		if (body != null) {
			body.y += Mth.sin(t * 0.08F) * 0.35F;
		}
		ModelPart cap = parts.get("cap");
		if (cap != null) {
			cap.zRot += Mth.sin(t * 0.1F) * 0.05F + Mth.sin(pos * 0.6662F * 2) * 0.08F * spd;
		}
		ModelPart core = parts.get("core");
		if (core != null) {
			float k = 1F + Mth.sin(t * 0.15F) * 0.06F;
			core.xScale = core.yScale = core.zScale = k;
		}
	}

	private void arm(String name, float swing, float attack) {
		ModelPart a = parts.get(name);
		if (a != null) {
			a.xRot += attack != 0 ? attack : swing;
		}
	}

	private void wing(String name, int sign, float beat, float lag) {
		ModelPart w = parts.get(name);
		if (w != null) {
			w.zRot += sign * beat;
		}
		ModelPart tip = parts.get(name + "_tip");
		if (tip != null) {
			tip.zRot += sign * lag;
		}
	}
}
