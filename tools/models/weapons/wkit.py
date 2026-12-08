"""무기 스킨 도구: 상자 조립 → 바닐라 아이템 모델 JSON + 재질 타일 텍스처 + 미리보기 PNG.

좌표는 아이템 모델 그대로 (1 = 1/16 블록, 허용 범위 -16..32). x 가운데 8, z 가운데 8.
칼·창·낫: 손잡이를 쥐는 점 = Weapon(grip=...), 날은 +y 쪽.
활: 손잡이 = (8, 8, 8), 활대는 ±y, 시위는 +x 쪽 (당기면 +x 로 감).
회전은 상자마다 한 축만 (z 가 기본). 각도 부호는 오른손 법칙 (앞에서 볼 때 +z 가 반시계).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from paint import hx, ramp  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'wildrpg')
PREVIEW = os.path.join(ROOT, 'design', 'models', 'weapons')
TEX = 128          # 텍스처 한 변 (px)
TILE = 32          # 재질 타일 한 변 (px) → 16 개
PX = 16 / TEX      # 텍스처 1px 의 uv 크기
LO, HI = -16, 32


# ---------------------------------------------------------------- 재질 무늬

def _rng(seed):
    return np.random.default_rng(seed)


def _smooth(a, k=2):
    for _ in range(k):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def pattern(kind, base, seed, glow=False):
    """TILE×TILE RGB 배열. 색 단계를 정수로 골라 도트 느낌을 유지."""
    r = ramp(base, 7, spread=0.2)
    rng = _rng(seed)
    n = rng.random((TILE, TILE))
    y, x = np.mgrid[0:TILE, 0:TILE]
    if kind == 'metal':      # 결 따라 긁힌 금속
        streak = _smooth(rng.random((1, TILE)).repeat(TILE, 0), 1)
        lv = (streak - .5) * 2.2 + (n - .5) * .8
    elif kind == 'stone':    # 얼룩 돌·현무암
        lv = (_smooth(rng.random((TILE, TILE)), 3) - .5) * 9 + (n - .5) * 1.2
    elif kind == 'glow':     # 발광: 밝은 쪽만
        lv = 1.2 + (_smooth(n, 1) - .5) * 3
    elif kind == 'wrap':     # 감은 가죽 (사선 줄)
        lv = np.where(((x + y) // 3) % 2 == 0, .8, -1.2) + (n - .5) * .6
    elif kind == 'crystal':  # 수정: 사선 결 + 반짝
        lv = ((x - y) % 9 < 2) * 1.6 + (n > .965) * 2.2 + (n - .5) * .7 - .3
    elif kind == 'wood':     # 나뭇결
        lv = np.sin(y * 1.3 + _smooth(rng.random((TILE, TILE)), 2) * 9) * 1.1 + (n - .5) * .5
    elif kind == 'cake':     # 스펀지 (구멍 점)
        lv = (n > .9) * -1.6 + (n < .05) * 1 + (_smooth(rng.random((TILE, TILE)), 2) - .5) * 3
    elif kind == 'seeds':    # 딸기 (씨 점)
        lv = ((x % 4 == 1) & (y % 5 == (x // 4) % 5)) * 3.4 + (n - .5) * .7
    else:                    # flat
        lv = (n - .5) * .7
    idx = np.clip(np.floor(3 + lv + .5), 0, 6).astype(int)
    pal = np.array(r)
    if kind == 'seeds':
        pal = pal.copy()
        pal[6] = hx('#ffe9a8')
    return pal[idx]


class Mat:
    def __init__(self, name, kind, color, glow=False, seed=0):
        self.name, self.kind, self.color, self.glow, self.seed = name, kind, color, glow, seed


# ---------------------------------------------------------------- 상자

class Box:
    __slots__ = ('a', 'b', 'mat', 'rot', 'faces')

    def __init__(self, a, b, mat, rot=None, faces=None):
        self.a = [min(p, q) for p, q in zip(a, b)]
        self.b = [max(p, q) for p, q in zip(a, b)]
        self.mat, self.rot, self.faces = mat, rot, faces

    def corners(self):
        (x0, y0, z0), (x1, y1, z1) = self.a, self.b
        pts = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
        if self.rot:
            axis, ang, org = self.rot
            pts = rotate(pts - org, axis, ang) + org
        return pts


def rotate(p, axis, deg):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    m = {'x': [[1, 0, 0], [0, c, -s], [0, s, c]],
         'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]],
         'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
    return p @ np.array(m).T


class Weapon:
    def __init__(self, name, title, mats, grip=(8, 8, 8), kind='blade'):
        self.name, self.title, self.kind = name, title, kind
        self.grip = np.array(grip, float)
        self.mats = {}
        for i, m in enumerate(mats):
            m.seed = m.seed or (sum(map(ord, name)) * 31 + i * 17)
            self.mats[m.name] = (i, m)
        self.boxes = []
        self.display = {}

    # 기본 상자 --------------------------------------------------------
    def box(self, a, b, mat, rot=None):
        """a, b: 마주보는 두 꼭짓점. rot = (축, 각도, 회전중심)."""
        bx = Box(a, b, mat, rot)
        self.boxes.append(bx)
        return bx

    def cbox(self, c, size, mat, rot=None):
        """가운데 c, 크기 size 인 상자. rot 중심을 안 주면 상자 가운데."""
        a = [c[i] - size[i] / 2 for i in range(3)]
        b = [c[i] + size[i] / 2 for i in range(3)]
        if rot and len(rot) == 2:
            rot = (rot[0], rot[1], list(c))
        return self.box(a, b, mat, rot)

    def seg(self, p, q, w, t, mat, axis='z', extend=0.0):
        """p→q 로 뻗는 막대 (xy 평면). w: 폭, t: z 두께. 끝을 extend 만큼 늘려 이음매를 메움."""
        p, q = np.array(p, float), np.array(q, float)
        d = q[:2] - p[:2]
        L = math.hypot(*d) + 2 * extend
        mid = (p + q) / 2
        ang = math.degrees(math.atan2(-d[0], d[1]))   # +y 를 d 쪽으로 돌리는 각
        zc = mid[2] if len(mid) > 2 else 8
        return self.cbox((mid[0], mid[1], zc), (w, L, t), mat, ('z', ang))

    def chain(self, pts, widths, t, mat, extend=0.25, z=8):
        out = []
        for i in range(len(pts) - 1):
            w = widths[i] if isinstance(widths, (list, tuple)) else widths
            out.append(self.seg((*pts[i], z), (*pts[i + 1], z), w, t, mat, extend=extend))
        return out

    def blade(self, y0, y1, width, mats, thick=(2.4, 1.6, .8), core=.42, step=1.0, cx=8, z=8):
        """단을 쌓은 칼날. width(y) → 폭. mats = (가운데, 비탈, 날끝) 재질. 같은 폭 단은 합침."""
        rows = []
        y = y0
        while y < y1 - 1e-6:
            h = min(step, y1 - y)
            rows.append([y, y + h, round(width(y + h / 2) * 4) / 4])
            y += h
        merged = []
        for r in rows:
            if merged and merged[-1][2] == r[2]:
                merged[-1][1] = r[1]
            else:
                merged.append(r)
        out = []
        for a, b, W in merged:
            if W <= 0:
                continue
            cw = max(.5, W * core)
            mw = (cw + W) / 2
            for k, (ww, tt, m) in enumerate(((W, thick[2], mats[2]), (mw, thick[1], mats[1]), (cw, thick[0], mats[0]))):
                e = .03 * k   # 안쪽 층을 조금 길게: 같은 높이 윗면끼리 겹쳐 깜빡이지 않게
                out.append(self.box((cx - ww / 2, max(LO, a - e), z - tt / 2), (cx + ww / 2, min(HI, b + e), z + tt / 2), m))
        return out

    def mirror_x(self, boxes, cx=8):
        """x = cx 기준 거울상 복사 (z 축 회전만 뒤집음)."""
        for bx in boxes:
            a = [2 * cx - bx.b[0], bx.a[1], bx.a[2]]
            b = [2 * cx - bx.a[0], bx.b[1], bx.b[2]]
            rot = None
            if bx.rot:
                axis, ang, org = bx.rot
                org = [2 * cx - org[0], org[1], org[2]]
                rot = (axis, -ang if axis in 'zy' else ang, org)
            self.box(a, b, bx.mat, rot)

    def mark(self):
        return len(self.boxes)

    def since(self, m):
        return self.boxes[m:]

    # 검사 --------------------------------------------------------------
    def check(self):
        for bx in self.boxes:
            for v in bx.a + bx.b:
                if v < LO or v > HI:
                    raise ValueError(f'{self.name}: 범위 밖 {bx.a} {bx.b}')
        if len(self.boxes) > 600:
            raise ValueError(f'{self.name}: 상자 {len(self.boxes)}개 (600 넘음)')

    # 내보내기 ----------------------------------------------------------
    def texture(self):
        img = np.zeros((TEX, TEX, 4), np.uint8)
        for i, m in self.mats.values():
            tx, ty = (i % 4) * TILE, (i // 4) * TILE
            img[ty:ty + TILE, tx:tx + TILE, :3] = pattern(m.kind, m.color, m.seed, m.glow)
            img[ty:ty + TILE, tx:tx + TILE, 3] = 255
        return Image.fromarray(img, 'RGBA')

    def _uv(self, mat, w, h, salt):
        i, _ = self.mats[mat]
        tx, ty = (i % 4) * TILE, (i // 4) * TILE
        pw, ph = max(1, min(TILE, round(w))), max(1, min(TILE, round(h)))
        rng = _rng(salt)
        ox = int(rng.integers(0, TILE - pw + 1))
        oy = int(rng.integers(0, TILE - ph + 1))
        u0, v0 = (tx + ox) * PX, (ty + oy) * PX
        return [round(u0, 4), round(v0, 4), round(u0 + pw * PX, 4), round(v0 + ph * PX, 4)]

    def elements(self):
        out = []
        for k, bx in enumerate(self.boxes):
            (x0, y0, z0), (x1, y1, z1) = bx.a, bx.b
            dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
            size = {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy),
                    'up': (dx, dz), 'down': (dx, dz)}
            faces = {f: {'uv': self._uv(bx.mat, *size[f], k * 7 + j), 'texture': '#skin'}
                     for j, f in enumerate(size)}
            el = {'from': [round(v, 4) for v in bx.a], 'to': [round(v, 4) for v in bx.b], 'faces': faces}
            if bx.rot:
                axis, ang, org = bx.rot
                el['rotation'] = {'origin': [round(v, 4) for v in org], 'x': 0, 'y': 0, 'z': 0}
                el['rotation'][axis] = round(ang, 3)
            if self.mats[bx.mat][1].glow:
                el['light_emission'] = 15
                el['shade'] = False
            out.append(el)
        return out

    def model_json(self):
        tid = f'wildrpg:item/weapon_skin/{self.name}'
        return {'gui_light': 'front', 'ambientocclusion': False,
                'textures': {'skin': tid, 'particle': tid},
                'display': self.display, 'elements': self.elements()}

    # 미리보기 ----------------------------------------------------------
    def preview(self, path, views=((0, 0), (35, -20)), size=420):
        imgs = [self._render(yaw, pitch, size) for yaw, pitch in views]
        W = size * len(imgs)
        sheet = Image.new('RGB', (W, size + 28), (28, 30, 42))
        for i, im in enumerate(imgs):
            sheet.paste(im, (i * size, 28))
        ImageDraw.Draw(sheet).text((8, 8), f'{self.name}  ({len(self.boxes)} boxes)', fill=(230, 230, 240))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sheet.save(path)

    def _render(self, yaw, pitch, size):
        light = np.array([-.4, .8, -.45])
        light /= np.linalg.norm(light)
        quads = []
        face_idx = {'west': (0, 1, 3, 2), 'east': (4, 6, 7, 5), 'down': (0, 4, 5, 1),
                    'up': (2, 3, 7, 6), 'north': (0, 2, 6, 4), 'south': (1, 5, 7, 3)}
        avg = {}
        for name, (i, m) in self.mats.items():
            p = pattern(m.kind, m.color, m.seed)
            avg[name] = p.reshape(-1, 3).mean(0)
        allp = []
        for bx in self.boxes:
            c = bx.corners()
            c = rotate(c - 8, 'y', yaw)
            c = rotate(c, 'x', pitch)
            allp.append(c)
            for f, idx in face_idx.items():
                q = c[list(idx)]
                nrm = np.cross(q[1] - q[0], q[3] - q[0])
                ln = np.linalg.norm(nrm)
                if ln < 1e-9:
                    continue
                nrm /= ln
                if nrm[2] > 0:   # 카메라는 -z 쪽에서 +z 를 봄
                    continue
                g = self.mats[bx.mat][1].glow
                shade = 1.0 if g else .45 + .55 * max(0, float(np.dot(nrm * [1, 1, -1], light * [1, 1, -1])))
                col = np.clip(avg[bx.mat] * shade * (1.25 if g else 1), 0, 255)
                quads.append((q[:, 2].mean(), q, tuple(int(v) for v in col)))
        allp = np.concatenate(allp)
        lo, hi = allp.min(0), allp.max(0)
        span = max(hi[0] - lo[0], hi[1] - lo[1]) + 4
        s = (size - 20) / span
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        im = Image.new('RGB', (size, size), (36, 38, 52))
        d = ImageDraw.Draw(im)
        for _, q, col in sorted(quads, key=lambda t: -t[0]):
            d.polygon([(size / 2 + (p[0] - cx) * s, size / 2 - (p[1] - cy) * s) for p in q], fill=col)
        return im

    # 손에 든 모습 -------------------------------------------------------
    def hold(self, third_rot, third_scale, first_rot, first_scale, first_shift=(1.1, 2.2, 1.1), third_shift=(0, 0, 0)):
        """grip 점이 손에 오도록 이동값 계산. 회전은 바닐라처럼 X→Y→Z (JOML rotationXYZ)."""
        off = (self.grip - 8)

        def shift(rot, s, base):
            R = (_rx(rot[0]) @ _ry(rot[1]) @ _rz(rot[2]))
            t = np.array(base, float) - R @ (off * s)
            return [round(float(v), 3) for v in t]

        def mirror(rot, t):
            return [rot[0], -rot[1], -rot[2]], t

        t3 = shift(third_rot, third_scale, third_shift)
        t1 = shift(first_rot, first_scale, first_shift)
        r3l, _ = mirror(third_rot, t3)
        r1l, _ = mirror(first_rot, t1)
        for v in t3 + t1:
            if abs(v) > 80:
                raise ValueError(f'{self.name}: 이동값 {v} 가 80 넘음')
        self.display = {
            'thirdperson_righthand': {'rotation': list(third_rot), 'translation': t3, 'scale': [third_scale] * 3},
            'thirdperson_lefthand': {'rotation': r3l, 'translation': t3, 'scale': [third_scale] * 3},
            'firstperson_righthand': {'rotation': list(first_rot), 'translation': t1, 'scale': [first_scale] * 3},
            'firstperson_lefthand': {'rotation': r1l, 'translation': t1, 'scale': [first_scale] * 3},
        }


def _rx(d):
    return rotate(np.eye(3), 'x', d).T


def _ry(d):
    return rotate(np.eye(3), 'y', d).T


def _rz(d):
    return rotate(np.eye(3), 'z', d).T


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')


def item_ref(name):
    return {'type': 'minecraft:model', 'model': f'wildrpg:item/weapon_skin/{name}'}


def export(w, stages=None):
    """stages: 활이면 {'' : Weapon, '_draw_0': Weapon, ...} (모두 같은 텍스처)."""
    stages = stages or {'': w}
    for st in stages.values():
        st.check()
        st.display = st.display or w.display
    w.texture().save(os.path.join(ASSETS, 'textures', 'item', 'weapon_skin', w.name + '.png'))
    for suffix, st in stages.items():
        dump(os.path.join(ASSETS, 'models', 'item', 'weapon_skin', w.name + suffix + '.json'), st.model_json())
    model = item_ref(w.name)
    if len(stages) > 1:
        model = {'type': 'minecraft:condition', 'property': 'minecraft:using_item', 'on_false': model,
                 'on_true': {'type': 'minecraft:range_dispatch', 'property': 'minecraft:use_duration', 'scale': .05,
                             'fallback': item_ref(w.name + '_draw_0'),
                             'entries': [{'threshold': .65, 'model': item_ref(w.name + '_draw_1')},
                                         {'threshold': .9, 'model': item_ref(w.name + '_draw_2')}]}}
    dump(os.path.join(ASSETS, 'items', 'weapon_skin', w.name + '.json'), {'model': model})
    w.preview(os.path.join(PREVIEW, w.name + '.png'))
    if len(stages) > 1:
        st = stages['_draw_2']
        st.preview(os.path.join(PREVIEW, w.name + '_draw.png'), views=((0, 0),))
