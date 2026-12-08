"""복셀 모델 도구: 읽기 쉬운 파이썬 스크립트 → 게임용 JSON + 손그림풍 텍스처(+발광) + 미리보기 PNG.

좌표 (작성용): 단위 = 픽셀(1/16 블록), y 위쪽, 발바닥 y=0, 앞쪽 = -z, 모델의 오른쪽 = -x.
cube 위치는 뼈 회전 전의 절대 좌표 (Blockbench 방식). 뼈 회전은 그 아래 전부를 pivot 기준으로 돌림.
게임 쪽 ModelPart 는 y 아래쪽(발 = 24) 이라 export 때 y → 24 - y 로 바꿈.
텍셀 밀도는 16px/블록 하나로 통일 (plan.md 4절, 믹셀 방지).
"""
import json
import math
import os

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'wildrpg')
BG = (28, 30, 42)

# 면 이름 (작성 좌표 기준) → MC Cube 의 면: 꼭짓점 인덱스, uv 사각형
#   v0=(x0,ymin,z0) v1=(x1,ymin,z0) v2=(x1,ymax,z0) v3=(x0,ymax,z0) v4..v7 = 같은 순서로 z1 (ymin = MC 위쪽 = 작성 top)
FACES = {
    'top': ((5, 4, 0, 1), lambda u, v, w, h, d: (u + d, v, u + d + w, v + d)),
    'bottom': ((2, 3, 7, 6), lambda u, v, w, h, d: (u + d + w, v + d, u + d + w + w, v)),
    'west': ((0, 4, 7, 3), lambda u, v, w, h, d: (u, v + d, u + d, v + d + h)),
    'front': ((1, 0, 3, 2), lambda u, v, w, h, d: (u + d, v + d, u + d + w, v + d + h)),
    'east': ((5, 1, 2, 6), lambda u, v, w, h, d: (u + d + w, v + d, u + d + w + d, v + d + h)),
    'back': ((4, 5, 6, 7), lambda u, v, w, h, d: (u + d + w + d, v + d, u + d + w + d + w, v + d + h)),
}
NORMALS = {'top': (0, 1, 0), 'bottom': (0, -1, 0), 'west': (-1, 0, 0), 'east': (1, 0, 0), 'front': (0, 0, -1), 'back': (0, 0, 1)}


class Texel:
    """칠할 텍셀 한 칸. face: 면 이름, fx/fy: 면 안 위치 (옆면은 밖에서 볼 때 왼→오, 위→아래), p: 작성 좌표 중심."""
    __slots__ = ('face', 'fx', 'fy', 'fw', 'fh', 'p', 'cube')


class Cube:
    def __init__(self, bone, frm, size, mat, tag):
        self.bone, self.mat, self.tag = bone, mat, tag
        self.x, self.y, self.z = frm
        self.w, self.h, self.d = size
        self.u = self.v = 0

    @property
    def uv_size(self):
        return 2 * (self.w + self.d), self.d + self.h

    def top(self):
        return self.y + self.h


class Bone:
    def __init__(self, name, parent, pivot, rot):
        self.name, self.parent, self.pivot, self.rot = name, parent, pivot, rot
        self.cubes = []


class Model:
    def __init__(self, name, group, seed=1, scale=1.0, attach=None):
        """scale: 게임에서 모델 전체 크기 배율 (텍셀 밀도는 그대로 두고 크기만 키울 때)."""
        self.name, self.group, self.seed, self.scale = name, group, seed, scale
        self.attach = attach  # 꾸미기: 'head' 면 플레이어 머리를, 'body' 면 몸통을 따라감
        self.bones = []
        self.by = {}
        self.tex_w = self.tex_h = 0

    def bone(self, name, parent=None, pivot=(0, 0, 0), rot=(0, 0, 0)):
        assert name not in self.by, name
        assert parent is None or parent in self.by, parent
        b = Bone(name, parent, tuple(pivot), tuple(rot))
        self.bones.append(b)
        self.by[name] = b
        return name

    def box(self, bone, frm, size, mat, tag=None):
        """frm = (x0, y0, z0) 작성 좌표 (y0 = 바닥), size = (w, h, d) 정수."""
        size = tuple(int(round(s)) for s in size)
        assert all(s >= 0 for s in size) and size[0] * size[1] + size[1] * size[2] + size[0] * size[2] > 0, size
        c = Cube(bone, tuple(frm), size, mat, tag)
        self.by[bone].cubes.append(c)
        return c

    def cbox(self, bone, center_x, y0, center_z, size, mat, tag=None):
        """x, z 가운데 기준으로 상자."""
        w, h, d = size
        return self.box(bone, (center_x - w / 2, y0, center_z - d / 2), size, mat, tag)

    def cubes(self):
        return [c for b in self.bones for c in b.cubes]

    # ---------- 텍스처 배치 (box UV, 큐브마다 자기 자리) ----------

    def pack(self):
        cubes = sorted(self.cubes(), key=lambda c: (-c.uv_size[1], -c.uv_size[0]))
        need = sum((a + 1) * (b + 1) for a, b in (c.uv_size for c in cubes))
        width = 64
        while width * width < need * 1.15 or width < max(c.uv_size[0] for c in cubes) + 1:
            width *= 2
        while True:
            x = y = row = 0
            for c in cubes:
                a, b = c.uv_size
                if x + a > width:
                    x, y, row = 0, y + row + 1, 0
                c.u, c.v = x, y
                x += a + 1
                row = max(row, b)
            height = y + row + 1
            h = 32
            while h < height:
                h *= 2
            if h <= width * 2:
                break
            width *= 2
        self.tex_w, self.tex_h = width, h

    # ---------- 칠하기 ----------

    def face_points(self, c, face):
        """면의 텍셀 (u,v) → 작성 좌표. MC Polygon 과 같은 꼭짓점-uv 대응."""
        x0, x1 = c.x, c.x + c.w
        ytop, ybot = c.y + c.h, c.y
        z0, z1 = c.z, c.z + c.d
        V = [(x0, ytop, z0), (x1, ytop, z0), (x1, ybot, z0), (x0, ybot, z0),
             (x0, ytop, z1), (x1, ytop, z1), (x1, ybot, z1), (x0, ybot, z1)]
        idx, uvf = FACES[face]
        u1, v1, u2, v2 = uvf(c.u, c.v, c.w, c.h, c.d)
        P0, P1, P2 = (np.array(V[i], float) for i in idx[:3])
        return P1, P0 - P1, P2 - P1, (u1, v1, u2, v2)

    def paint(self):
        self.pack()
        tex = np.zeros((self.tex_h, self.tex_w, 4), np.uint8)
        glow = np.zeros((self.tex_h, self.tex_w, 4), np.uint8)
        t = Texel()
        for c in self.cubes():
            for face in FACES:
                P1, A, B, (u1, v1, u2, v2) = self.face_points(c, face)
                us, vs = range(min(u1, u2), max(u1, u2)), range(min(v1, v2), max(v1, v2))
                if not us or not vs:
                    continue
                for vv in vs:
                    for uu in us:
                        a = (uu + 0.5 - u1) / (u2 - u1)
                        b = (vv + 0.5 - v1) / (v2 - v1)
                        t.face, t.cube = face, c
                        t.p = P1 + a * A + b * B
                        t.fw, t.fh = len(us), len(vs)
                        t.fx, t.fy = uu - min(u1, u2), vv - min(v1, v2)
                        out = c.mat(t)
                        if out is None:
                            continue
                        rgb, lit = out
                        tex[vv, uu] = (*rgb, 255)
                        if lit:
                            glow[vv, uu] = (*rgb, 255)
        self.tex, self.glow = tex, glow
        return tex, glow

    def glow_ratio(self):
        a = self.tex[..., 3] > 0
        return float((self.glow[..., 3] > 0).sum()) / max(1, a.sum())

    # ---------- 내보내기 ----------

    def mc_pivot(self, name):
        if name is None:
            return np.zeros(3)
        x, y, z = self.by[name].pivot
        return np.array([x, 24 - y, z], float)

    def to_json(self):
        bones = []
        for b in self.bones:
            pv = self.mc_pivot(b.name)
            off = pv - self.mc_pivot(b.parent)
            rx, ry, rz = (math.radians(a) for a in b.rot)
            cubes = []
            for c in b.cubes:
                cubes.append([round(c.x - pv[0], 3), round((24 - c.y - c.h) - pv[1], 3), round(c.z - pv[2], 3),
                              c.w, c.h, c.d, c.u, c.v])
            bones.append({'name': b.name, 'parent': b.parent, 'pivot': [round(v, 3) for v in off],
                          'rot': [round(-rx, 5), round(ry, 5), round(-rz, 5)], 'cubes': cubes})
        return {'texture': [self.tex_w, self.tex_h], 'bones': bones}

    def export(self):
        if not hasattr(self, 'tex'):
            self.paint()
        d = os.path.join(ASSETS, 'voxel')
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, self.name + '.json'), 'w', encoding='utf-8') as f:
            json.dump({**self.to_json(), 'glow': bool((self.glow[..., 3] > 0).any()), 'scale': self.scale, **({'attach': self.attach} if self.attach else {})}, f, separators=(',', ':'))
        td = os.path.join(ASSETS, 'textures', 'entity', 'voxel')
        os.makedirs(td, exist_ok=True)
        base = self.tex
        armor_cubes = [c for c in self.cubes() if c.bone.startswith('armor')]
        if armor_cubes:
            base = self.tex.copy()
            armor = np.zeros_like(self.tex)
            for c in armor_cubes:
                w, h = c.uv_size
                area = np.s_[c.v:c.v + h, c.u:c.u + w]
                armor[area] = self.tex[area]
                base[area] = 0
            Image.fromarray(armor, 'RGBA').save(os.path.join(td, self.name + '_armor.png'))
        Image.fromarray(base, 'RGBA').save(os.path.join(td, self.name + '.png'))
        Image.fromarray(self.glow, 'RGBA').save(os.path.join(td, self.name + '_glow.png'))

    # ---------- 미리보기: 게임의 ModelPart 계산을 그대로 따라 그림 ----------

    def preview(self, out=None, pose=None):
        data = self.to_json()
        tex = self.tex.astype(np.float32) / 255
        glow = self.glow[..., 3] > 0
        views = [render(data, tex, glow, yaw, pose) for yaw in (-35, 145)]
        hgt = max(v.height for v in views)
        sheet = Image.new('RGBA', (sum(v.width for v in views) + 60, hgt + 40), BG + (255,))
        x = 20
        for v in views:
            sheet.alpha_composite(v, (x, 20 + (hgt - v.height) // 2))
            x += v.width + 20
        out = out or os.path.join(ROOT, 'design', 'models', self.group, self.name + '.png')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sheet.convert('RGB').save(out)
        return out


def rot_mat(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


def render(data, tex, glow, yaw_deg, pose=None, px=520, ss=2):
    """ortho 3/4 뷰. yaw_deg: 카메라가 모델 둘레를 도는 각 (0 = 정면)."""
    mats = {}
    for b in data['bones']:
        M = np.eye(4)
        M[:3, 3] = b['pivot']
        r = list(b['rot'])
        if pose and b['name'] in pose:
            r = [a + d for a, d in zip(r, pose[b['name']])]
        M[:3, :3] = rot_mat(*r)
        mats[b['name']] = (mats[b['parent']] if b['parent'] else np.eye(4)) @ M
    # 엔티티 렌더: MC 모델 좌표 → 월드 = (x, -y, -z)
    flip = np.diag([1.0, -1.0, -1.0])
    yaw = math.radians(yaw_deg)
    pitch = math.radians(20)
    # 카메라는 월드 +z (모델 정면) 쪽에서 바라봄
    fwd = -np.array([-math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])
    up0 = np.array([0, 1.0, 0])
    right = np.cross(fwd, up0)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    light = np.array([-0.35, 0.85, 0.45])
    light /= np.linalg.norm(light)

    polys = []
    for b in data['bones']:
        M = mats[b['name']]
        for x, y, z, w, h, d, u, v in b['cubes']:
            xs, ys, zs = (x, x + w), (y, y + h), (z, z + d)
            V = [(xs[0], ys[0], zs[0]), (xs[1], ys[0], zs[0]), (xs[1], ys[1], zs[0]), (xs[0], ys[1], zs[0]),
                 (xs[0], ys[0], zs[1]), (xs[1], ys[0], zs[1]), (xs[1], ys[1], zs[1]), (xs[0], ys[1], zs[1])]
            V = np.array([(M @ np.array([*p, 1]))[:3] for p in V]) @ flip.T
            center = V.mean(0)
            for face, (idx, uvf) in FACES.items():
                uv = uvf(u, v, w, h, d)
                if uv[0] == uv[2] or uv[1] == uv[3]:
                    continue
                P = V[list(idx)]
                n = P.mean(0) - center
                if np.linalg.norm(n) < 1e-6:
                    n = np.cross(P[0] - P[1], P[2] - P[1])
                n = n / (np.linalg.norm(n) + 1e-9)
                if n @ fwd >= 0:
                    continue
                polys.append((P, uv, n))
    allp = np.concatenate([p[0] for p in polys])
    sx, sy = allp @ right, allp @ up
    span = max(sx.max() - sx.min(), sy.max() - sy.min())
    S = (px - 40) / span * ss
    W = int((sx.max() - sx.min()) * S + 40 * ss)
    H = int((sy.max() - sy.min()) * S + 40 * ss)
    ox, oy = -sx.min() * S + 20 * ss, sy.max() * S + 20 * ss
    img = np.zeros((H, W, 4), np.float32)
    zbuf = np.full((H, W), np.inf)
    th, tw = tex.shape[:2]
    for P, (u1, v1, u2, v2), n in polys:
        Q = np.stack([P @ right * S + ox, -(P @ up) * S + oy], 1)
        dep = P @ fwd
        x0, x1 = int(max(0, Q[:, 0].min())), int(min(W - 1, Q[:, 0].max() + 1))
        y0, y1 = int(max(0, Q[:, 1].min())), int(min(H - 1, Q[:, 1].max() + 1))
        if x1 <= x0 or y1 <= y0:
            continue
        A, B = Q[0] - Q[1], Q[2] - Q[1]
        det = A[0] * B[1] - A[1] * B[0]
        if abs(det) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        rx, ry = gx - Q[1, 0], gy - Q[1, 1]
        a = (rx * B[1] - ry * B[0]) / det
        bb = (A[0] * ry - A[1] * rx) / det
        inside = (a >= 0) & (a <= 1) & (bb >= 0) & (bb <= 1)
        if not inside.any():
            continue
        depth = dep[1] + a * (dep[0] - dep[1]) + bb * (dep[2] - dep[1])
        tu = np.clip(np.floor(u1 + a * (u2 - u1)), min(u1, u2), max(u1, u2) - 1).astype(int)
        tv = np.clip(np.floor(v1 + bb * (v2 - v1)), min(v1, v2), max(v1, v2) - 1).astype(int)
        col = tex[tv % th, tu % tw]
        g = glow[tv % th, tu % tw]
        ok = inside & (col[..., 3] > 0.5) & (depth < zbuf[y0:y1, x0:x1])
        lam = 0.58 + 0.42 * max(0.0, float(n @ light))
        rgb = col[..., :3] * np.where(g, 1.0, lam)[..., None]
        zb = zbuf[y0:y1, x0:x1]
        zb[ok] = depth[ok]
        im = img[y0:y1, x0:x1]
        im[ok, :3] = rgb[ok]
        im[ok, 3] = 1
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA')
    return out.resize((W // ss, H // ss), Image.LANCZOS)
