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
LO, HI = -16, 32


# ---------------------------------------------------------------- 재질 무늬
# 텍셀마다 칠함: 무늬는 작성 좌표(p) 기준이라 붙은 상자끼리 이어지고, 면 테두리는 밝게/어둡게 (도트 베벨).

from paint import cells, h3, vnoise  # noqa: E402


class Mat:
    def __init__(self, name, kind, color, glow=False, seed=0, rim=1.0, accent=None):
        self.name, self.kind, self.color, self.glow, self.seed, self.rim = name, kind, color, glow, seed, rim
        self.ramp = ramp(color, 7, spread=.26 if not glow else .16)
        self.accent = hx(accent) if accent else None

    def texel(self, p, fx, fy, fw, fh, face):
        k, n = self.kind, h3(p[0] * 1.37 + .1, p[1] * 1.37 + .2, p[2] * 1.37 + .3, self.seed)
        lv = (n - .5) * .7
        if k == 'stone':
            d1, d2, cid = cells(p, 3.2, self.seed)
            lv += (cid - .5) * 1.6 + (vnoise(p, 2.5, self.seed) - .5) * 1.5
            if d2 - d1 < .35:
                lv -= 2.6
        elif k == 'metal':
            lv += (vnoise((p[0] * .3, p[1] * 2.2, p[2] * .3), 1.5, self.seed) - .5) * 1.6
        elif k == 'crystal':
            lv += 1.4 if ((p[0] - p[1] + p[2]) % 5) < 1.2 else -.2
            lv += 2.4 if n > .95 else 0
        elif k == 'glow':
            cx, cy = abs(fx + .5 - fw / 2) / max(1, fw / 2), abs(fy + .5 - fh / 2) / max(1, fh / 2)
            lv = 1.2 - max(cx, cy) * 1.6 + (n - .5) * 1.4
        elif k == 'wrap':
            lv += 1.0 if int(p[1] * 1.0 + p[0] + p[2]) % 3 == 0 else -.5
        elif k == 'wood':
            lv += math.sin(p[1] * 1.6 + vnoise(p, 3, self.seed) * 7) * 1.1
        elif k == 'cake':
            lv += -2.2 if n > .9 else (vnoise(p, 2, self.seed) - .5) * 2
        elif k == 'seeds':
            if n > .86:
                return self.accent or hx('#ffe9a8')
        elif k == 'rune':   # 금속 + 빛나는 글자 칸
            lv += (vnoise((p[0] * .3, p[1] * 2.2, p[2] * .3), 1.5, self.seed) - .5) * 1.2
        # 테두리 베벨
        if self.rim and face not in ('up', 'down'):
            if fh >= 2 and fy == 0:
                lv += 1.2 * self.rim
            elif fh >= 3 and fy == fh - 1:
                lv -= 1.0 * self.rim
            if fw >= 3 and (fx == 0 or fx == fw - 1):
                lv -= .5 * self.rim
        elif face == 'up':
            lv += .8
        elif face == 'down':
            lv -= 1.2
        i = int(math.floor(3 + lv + .5))
        return self.ramp[max(0, min(6, i))]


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
    def __init__(self, name, title, mats, grip=(8, 8, 8), kind='blade', folder='weapon_skin', preview='weapons'):
        self.name, self.title, self.kind = name, title, kind
        self.folder, self.preview_dir = folder, preview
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

    def ring(self, c, r, t, mat, plane='xz', rot=0):
        """사각 고리 (가운데 c, 안쪽 반지름 r, 굵기 t). plane: 고리가 놓인 평면."""
        x, y, z = c
        out = []
        if plane == 'xz':      # 자루를 감는 고리
            out.append(self.box((x - r - t, y - t / 2, z - r - t), (x + r + t, y + t / 2, z - r), mat))
            out.append(self.box((x - r - t, y - t / 2, z + r), (x + r + t, y + t / 2, z + r + t), mat))
            out.append(self.box((x - r - t, y - t / 2, z - r), (x - r, y + t / 2, z + r), mat))
            out.append(self.box((x + r, y - t / 2, z - r), (x + r + t, y + t / 2, z + r), mat))
        else:                  # xy: 앞에서 보이는 고리
            ro = ('z', rot, [x, y, z]) if rot else None
            out.append(self.box((x - r - t, y + r, z - t / 2), (x + r + t, y + r + t, z + t / 2), mat, ro))
            out.append(self.box((x - r - t, y - r - t, z - t / 2), (x + r + t, y - r, z + t / 2), mat, ro))
            out.append(self.box((x - r - t, y - r, z - t / 2), (x - r, y + r, z + t / 2), mat, ro))
            out.append(self.box((x + r, y - r, z - t / 2), (x + r + t, y + r, z + t / 2), mat, ro))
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
    def elements(self, atlas):
        out = []
        for bx in self.boxes:
            uv = atlas.uv(bx)
            el = {'from': [round(v, 4) for v in bx.a], 'to': [round(v, 4) for v in bx.b],
                  'faces': {f: {'uv': uv[f], 'texture': '#skin'} for f in FACE_ORDER}}
            if bx.rot:
                axis, ang, org = bx.rot
                el['rotation'] = {'origin': [round(v, 4) for v in org], 'x': 0, 'y': 0, 'z': 0}
                el['rotation'][axis] = round(ang, 3)
            if self.mats[bx.mat][1].glow:
                el['light_emission'] = 15
                el['shade'] = False
            out.append(el)
        return out

    def model_json(self, atlas):
        tid = f'wildrpg:item/{self.folder}/{self.name}'
        return {'gui_light': 'front', 'ambientocclusion': False,
                'textures': {'skin': tid, 'particle': tid},
                'display': self.display, 'elements': self.elements(atlas)}

    # 미리보기 (텍스처 입힘) ---------------------------------------------
    def preview(self, path, atlas, views=((0, 0), (35, -20)), size=480, title=None):
        imgs = [self.render(atlas, yaw, pitch, size) for yaw, pitch in views]
        sheet = Image.new('RGB', (size * len(imgs), size), (24, 26, 36))
        for i, im in enumerate(imgs):
            sheet.paste(im, (i * size, 0))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sheet.save(path)

    def render(self, atlas, yaw, pitch, size, bg=(58, 62, 78)):
        tex = atlas.image.convert('RGB')
        S = 3  # 슈퍼샘플
        W = size * S
        light = np.array([-.35, .75, -.55])
        light /= np.linalg.norm(light)
        allp, quads = [], []
        for bx in self.boxes:
            c = bx.corners()
            c = rotate(c - 8, 'y', yaw)
            c = rotate(c, 'x', pitch)
            c[:, 0] *= -1          # 카메라는 -z 에서 +z 를 봄 → 화면 오른쪽 = -x
            allp.append(c)
            ctr = c.mean(0)
            uv = atlas.px(bx)
            for f in FACE_ORDER:
                q = c[list(FACE_CORNERS[f])]   # 텍스처 (u0,v0) (u1,v0) (u1,v1) (u0,v1) 에 맞는 순서
                nrm = q.mean(0) - ctr
                ln = np.linalg.norm(nrm)
                if ln < 1e-9 or nrm[2] / ln > -1e-4:
                    continue
                nrm /= ln
                glow = self.mats[bx.mat][1].glow
                shade = 1.0 if glow else .5 + .6 * max(0, float(nrm @ light))
                quads.append((q[:, 2].mean(), q, uv[f], shade, glow))
        allp = np.concatenate(allp)
        lo, hi = allp.min(0), allp.max(0)
        span = max(hi[0] - lo[0], hi[1] - lo[1]) + 3
        sc = (W - 30 * S) / span
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        canvas = Image.new('RGB', (W, W), bg)
        glowmask = Image.new('L', (W, W), 0)
        for _, q, (u0, v0, u1, v1), shade, glow in sorted(quads, key=lambda t: -t[0]):
            pts = [(W / 2 + (p[0] - cx) * sc, W / 2 - (p[1] - cy) * sc) for p in q]
            src = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            x0, y0 = int(max(0, min(xs))), int(max(0, min(ys)))
            x1, y1 = int(min(W, max(xs) + 1)), int(min(W, max(ys) + 1))
            if x1 - x0 < 1 or y1 - y0 < 1:
                continue
            loc = [(p[0] - x0, p[1] - y0) for p in pts]
            try:
                coef = _persp(loc, src)
            except np.linalg.LinAlgError:
                continue
            patch = tex.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, coef, Image.NEAREST)
            if shade != 1.0:
                patch = Image.eval(patch, lambda v, s=shade: min(255, int(v * s)))
            mask = Image.new('L', (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(mask).polygon(loc, fill=255)
            canvas.paste(patch, (x0, y0), mask)
            if glow:
                glowmask.paste(255, (x0, y0), mask)
            else:
                glowmask.paste(0, (x0, y0), mask)
        # 발광 번짐
        from PIL import ImageFilter
        g = Image.composite(canvas, Image.new('RGB', (W, W), 0), glowmask).filter(ImageFilter.GaussianBlur(6 * S))
        arr = np.clip(np.asarray(canvas, float) + np.asarray(g, float) * .9, 0, 255).astype(np.uint8)
        return Image.fromarray(arr).resize((size, size), Image.LANCZOS)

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


def item_ref(name, folder='weapon_skin'):
    return {'type': 'minecraft:model', 'model': f'wildrpg:item/{folder}/{name}'}


FACE_ORDER = ('north', 'south', 'east', 'west', 'up', 'down')
# corners() 순서: i = ix*4 + iy*2 + iz  (x0/x1, y0/y1, z0/z1)
# 면마다 텍스처 (u0,v0),(u1,v0),(u1,v1),(u0,v1) 에 오는 꼭짓점 (밖에서 볼 때 위왼, 위오, 아래오, 아래왼)
FACE_CORNERS = {
    'north': (6, 2, 0, 4),   # -z 면: 왼쪽 = x1
    'south': (3, 7, 5, 1),   # +z 면: 왼쪽 = x0
    'east': (7, 6, 4, 5),    # +x 면: 왼쪽 = z1
    'west': (2, 3, 1, 0),    # -x 면: 왼쪽 = z0
    'up': (2, 6, 7, 3),      # 위: 위쪽 = z0
    'down': (1, 5, 4, 0),    # 아래: 위쪽 = z1
}


def _corner_local(bx, i):
    return np.array([bx.b[0] if i & 4 else bx.a[0], bx.b[1] if i & 2 else bx.a[1], bx.b[2] if i & 1 else bx.a[2]])


def _persp(dst, src):
    """dst(화면) → src(텍스처) 원근 변환 계수 (PIL PERSPECTIVE)."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return tuple(np.linalg.solve(np.array(A, float), np.array(B, float)))


class Atlas:
    """상자의 면마다 자기 텍셀 칸을 줌 (1텍셀 = 1단위). 같은 상자(모양+재질)는 한 번만."""

    def __init__(self, weapon_list):
        self.slots = {}
        faces = []
        for w in weapon_list:
            for bx in w.boxes:
                key = self.key(bx)
                if key in self.slots:
                    continue
                self.slots[key] = {}
                dx, dy, dz = (bx.b[i] - bx.a[i] for i in range(3))
                dims = {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy),
                        'up': (dx, dz), 'down': (dx, dz)}
                for f in FACE_ORDER:
                    fw, fh = (max(1, int(math.ceil(v - .2))) for v in dims[f])
                    faces.append((fh, fw, key, f, bx, w))
        faces.sort(key=lambda t: (-t[0], -t[1]))
        for size in (64, 128, 256, 512):
            pos = self._pack(faces, size)
            if pos:
                break
        else:
            raise ValueError('텍스처가 512 를 넘음')
        self.size = size
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        px = img.load()
        for (fh, fw, key, f, bx, w), (x, y) in zip(faces, pos):
            self.slots[key][f] = (x, y, x + fw, y + fh)
            mat = w.mats[bx.mat][1]
            q = [_corner_local(bx, i) for i in FACE_CORNERS[f]]
            for ty in range(fh):
                for tx in range(fw):
                    u, v = (tx + .5) / fw, (ty + .5) / fh
                    p = q[0] + (q[1] - q[0]) * u + (q[3] - q[0]) * v
                    r, g, b = mat.texel(p, tx, ty, fw, fh, f)
                    px[x + tx, y + ty] = (int(r), int(g), int(b), 255)
        self.image = img

    @staticmethod
    def key(bx):
        return (tuple(round(v, 3) for v in bx.a + bx.b), bx.mat)

    @staticmethod
    def _pack(faces, size):
        pos, x, y, row = [], 0, 0, 0
        for fh, fw, *_ in faces:
            if fw > size:
                return None
            if x + fw > size:
                x, y, row = 0, y + row, 0
            if y + fh > size:
                return None
            pos.append((x, y))
            x += fw
            row = max(row, fh)
        return pos

    def px(self, bx):
        return self.slots[self.key(bx)]

    def uv(self, bx):
        k = 16 / self.size
        return {f: [round(v * k, 5) for v in r] for f, r in self.px(bx).items()}


def export(w, stages=None):
    """stages: 활이면 {'' : Weapon, '_draw_0': Weapon, ...} (모두 한 텍스처)."""
    stages = stages or {'': w}
    for st in stages.values():
        st.check()
        st.display = st.display or w.display
    atlas = Atlas(list(stages.values()))
    os.makedirs(os.path.join(ASSETS, 'textures', 'item', w.folder), exist_ok=True)
    atlas.image.save(os.path.join(ASSETS, 'textures', 'item', w.folder, w.name + '.png'))
    for suffix, st in stages.items():
        dump(os.path.join(ASSETS, 'models', 'item', w.folder, w.name + suffix + '.json'), st.model_json(atlas))
    model = item_ref(w.name, w.folder)
    if len(stages) > 1:
        model = {'type': 'minecraft:condition', 'property': 'minecraft:using_item', 'on_false': model,
                 'on_true': {'type': 'minecraft:range_dispatch', 'property': 'minecraft:use_duration', 'scale': .05,
                             'fallback': item_ref(w.name + '_draw_0'),
                             'entries': [{'threshold': .65, 'model': item_ref(w.name + '_draw_1')},
                                         {'threshold': .9, 'model': item_ref(w.name + '_draw_2')}]}}
    dump(os.path.join(ASSETS, 'items', w.folder, w.name + '.json'), {'model': model})
    w.preview(os.path.join(ROOT, 'design', 'models', w.preview_dir, w.name + '.png'), atlas)
    if len(stages) > 1:
        stages['_draw_2'].preview(os.path.join(PREVIEW, w.name + '_draw.png'), atlas, views=((0, 0),))
