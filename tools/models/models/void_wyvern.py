"""공허 와이번 (탈것, 비행). 흑요석 비늘 몸에 보라 균열, 찢어진 막 날개, 금장 안장, 꼬리 끝 칼날."""
import math

from paint import ramp, pick, form, tex_jitter, vnoise, h3
from vox import Model

SCALE = ramp('#2c2440', spread=0.13, hue=0.03)
BELLY = ramp('#5d4c72', spread=0.15)
MEMB = ramp('#4b2c6e', spread=0.16)
HORN = ramp('#b4a9c8', spread=0.2)
LEATHER = ramp('#4e3128', spread=0.14)
GOLD = ramp('#d0a246', spread=0.2)
GLOW = ramp('#9d4dff', spread=0.22, hue=0.02)


def axes(t):
    """면 위의 (가로, 세로) 작성 좌표: 비늘 무늬를 면 방향에 맞춰 깔기 위해."""
    x, y, z = t.p
    if t.face in ('top', 'bottom'):
        return x, z
    if t.face in ('front', 'back'):
        return x, y
    return z, y


def scales(cracks=True, seed=1, base=SCALE):
    """엇갈린 비늘 줄 + 비늘마다 윗가장자리 하이라이트 + 흐르는 보라 균열(발광)."""
    def m(t):
        a, b = axes(t)
        row = math.floor(b / 2)
        col = math.floor((a + (row % 2) * 1.5) / 3)
        in_row = b - row * 2
        seam = (a + (row % 2) * 1.5) - col * 3 < 1.0
        if cracks and seam and t.face != 'bottom' and vnoise(t.p, 4, seed + 40) > 0.7:
            return pick(GLOW, 0.4 + vnoise(t.p, 2, seed + 41)), True
        lv = (h3(col, row, seed) - 0.5) * 1.0
        lv += 0.9 if in_row >= 1.0 else -0.2
        if (a + (row % 2) * 1.5) - col * 3 < 1.0:
            lv -= 0.6
        lv += form(t, 0.4, 0.6, 0.3) + tex_jitter(t, seed, 0.15)
        return pick(base, lv), False
    return m


def belly(t):
    a, b = axes(t)
    lv = (0.5 if math.floor(b if t.face not in ('top', 'bottom') else -b) % 3 else -1.0) + form(t, 0.3, 0.4, 0.5) + tex_jitter(t, 3, 0.2)
    return pick(BELLY, lv), False


def horn(base_z, length, axis=2):
    def m(t):
        k = min(1, abs(t.p[axis] - base_z) / length)
        return pick(HORN, -1.6 + 3.0 * k + form(t, 0.3, 0.4, 0) * 0.5 + tex_jitter(t, 6, 0.2)), False
    return m


def spine(t):
    tip = t.face == 'top' or t.fy == 0
    return (pick(HORN, 0.2) if tip else pick(SCALE, 0.6 + form(t, 0, 0.5, 0.3))), False


def leather(t):
    lv = form(t, 0.6, 0.7, 0.5) + tex_jitter(t, 8, 0.25)
    if t.face == 'top' and (t.fy in (0, t.fh - 1)) and t.fx % 2 == 0:
        return pick(GOLD, 0.2), False
    if t.face != 'top' and t.fy == t.fh - 1 and t.fh > 2:
        return pick(GOLD, -0.4), False
    if t.face == 'top' and (t.fx + 2 * t.fy) % 7 == 0:
        lv -= 0.8
    return pick(LEATHER, lv), False


def gold(t):
    return pick(GOLD, form(t, 0.8, 0.8, 0.3) + tex_jitter(t, 9, 0.3)), False


def membrane(span_x0, span, chord_z0, chord, taper, dark=0.0, veins=True):
    """막 날개: 날개 뼈 쪽은 진하고 끝으로 갈수록 밝은 보라, 손가락 뼈 줄기, 뒷가장자리는 찢어짐(투명)."""
    def m(t):
        x, y, z = t.p
        u = min(1, max(0, abs(x - span_x0) / span))
        depth = chord * (1 - taper * u)
        v = (z - chord_z0) / max(1, depth)
        tear = 0.82 + 0.18 * vnoise((x * 1.7, 0, z), 2.2, 77) - 0.12 * (h3(x, 0, 0, 78) > 0.8)
        if v > tear or v < 0:
            return None
        for k in range(3):
            fz = chord_z0 + depth * (0.18 + 0.32 * k) * (0.35 + 0.65 * u)
            if veins and abs(z - fz) < 0.5 and u > 0.05:
                return pick(GLOW, -0.6 + 0.8 * u), True
        lv = -0.8 - dark + 1.6 * v + (vnoise(t.p, 3, 79) - 0.5) * 0.8
        if t.face == 'bottom':
            lv += 0.4
        return pick(MEMB, lv), False
    return m


def eye_decal(base, z_front):
    def m(t):
        x, y, z = t.p
        if t.face in ('west', 'east') and 21 <= y < 22 and z_front + 2 <= z < z_front + 5:
            return pick(GLOW, 1.6 if z < z_front + 4 else 0.6), True
        if t.face in ('west', 'east') and 22 <= y < 23 and z_front + 2 <= z < z_front + 5:
            return pick(SCALE, -2), False
        return base(t)
    return m


def snout_decal(base):
    def m(t):
        x, y, z = t.p
        if t.face == 'front' and 19 <= y < 20 and (abs(x) > 1 and abs(x) < 3):
            return pick(SCALE, -2), False
        if t.face in ('west', 'east', 'front') and 16 <= y < 17 and math.floor(z) % 2 == 0:
            return pick(HORN, 1.5), False
        return base(t)
    return m


def build():
    m = Model('void_wyvern', 'mounts', seed=5, scale=1.3)
    body = m.bone('body', pivot=(0, 18, 0))
    m.box(body, (-7, 12, -12), (14, 12, 23), scales(seed=1))
    m.box(body, (-6, 11, -10), (12, 1, 19), belly)
    m.box(body, (-6, 13, 11), (12, 10, 5), scales(seed=2))
    for z in (-11, -7, 6, 10):
        m.box(body, (-1, 24, z), (2, 3 if z in (-11, 10) else 2, 2), spine)
    # 안장: 가죽 + 금 테두리, 앞 손잡이, 뒤 등받이, 옆 덮개
    m.box(body, (-5, 24, -5), (10, 1, 9), leather)
    m.box(body, (-4, 25, 3), (8, 2, 1), leather)
    m.box(body, (-1, 25, -6), (2, 2, 1), gold)
    for side in (-1, 1):
        x = -8 if side < 0 else 7
        m.box(body, (x, 18, -3), (1, 7, 5), leather)
        m.box(body, (x + side * 0.5, 15, -1), (1, 3, 1), gold)
    # 긴 목 두 마디 + 머리 (목을 들어 올리고 머리는 다시 수평으로)
    neck = m.bone('neck', body, pivot=(0, 19, -11), rot=(30, 0, 0))
    m.box(neck, (-4, 15, -21), (8, 8, 11), scales(seed=3))
    m.box(neck, (-3, 14, -20), (6, 1, 9), belly)
    neck2 = m.bone('neck2', neck, pivot=(0, 19, -20), rot=(24, 0, 0))
    m.box(neck2, (-3.5, 15.5, -30), (7, 7, 11), scales(seed=8))
    m.box(neck2, (-2.5, 14.5, -29), (5, 1, 9), belly)
    for z in (-19, -15, -28, -24):
        m.box(neck if z > -20 else neck2, (-1, 23 if z > -20 else 22.5, z), (2, 3, 2), spine)
    head = m.bone('head', neck2, pivot=(0, 19, -29), rot=(-58, 0, 0))
    m.box(head, (-5, 15, -40), (10, 9, 12), eye_decal(scales(cracks=False, seed=4), -40))
    m.box(head, (-6, 22, -39), (12, 2, 4), scales(cracks=False, seed=5))
    m.box(head, (-3.5, 16, -49), (7, 6, 9), snout_decal(scales(cracks=False, seed=6)))
    jaw = m.bone('jaw', head, pivot=(0, 17, -30))
    m.box(jaw, (-3, 14, -48), (6, 2, 18), belly)
    for side, name in ((-1, 'horn_r'), (1, 'horn_l')):
        hb = m.bone(name, head, pivot=(3.5 * side, 23, -31), rot=(28, 0, -12 * side))
        x0 = 2.5 if side > 0 else -4.5
        m.box(hb, (x0, 22, -31), (2, 2, 10), horn(-31, 14))
        m.box(hb, (x0 + 0.5 * side, 22.5, -21), (1, 1, 4), horn(-31, 14))
        m.box(head, (5 * side - (1 if side > 0 else 0), 18, -31), (1, 3, 2), horn(-31, 4))
        frill = m.bone(f'frill_{name[-1]}', head, pivot=(5 * side, 20, -29), rot=(10, 0, 30 * side))
        m.box(frill, (5 * side - (0 if side > 0 else 1), 20, -29), (1, 4, 2), horn(20, 4, 1))
    # 다리
    for side, s in ((-1, 'r'), (1, 'l')):
        fx = 4 if side > 0 else -8
        leg = m.bone(f'leg_f{s}', body, pivot=(6 * side, 15, -8))
        m.box(leg, (fx, 5, -10), (4, 10, 5), scales(cracks=False, seed=10))
        m.box(leg, (fx - 0.5, 0, -12), (5, 3, 7), scales(cracks=False, seed=11))
        for k in range(3):
            m.box(leg, (fx - 0.5 + k * 2, 0, -14), (1, 1, 2), horn(-12, 2))
        hx0 = 4 if side > 0 else -10
        leg = m.bone(f'leg_b{s}', body, pivot=(6 * side, 18, 9))
        m.box(leg, (hx0, 9, 4), (6, 11, 9), scales(cracks=False, seed=12))
        m.box(leg, (hx0 + 1, 3, 8), (4, 6, 4), scales(cracks=False, seed=13))
        m.box(leg, (hx0, 0, 4), (6, 3, 9), scales(cracks=False, seed=14))
        for k in range(3):
            m.box(leg, (hx0 + 0.5 + k * 2, 0, 2), (1, 1, 2), horn(4, 2))
    # 날개: 안쪽 + 바깥 마디 (바깥이 늦게 따라 펄럭임). 막 두 겹 + 손가락 뼈 + 발광 핏줄
    for side, s in ((-1, 'r'), (1, 'l')):
        wing = m.bone(f'wing_{s}', body, pivot=(7 * side, 23, -7), rot=(0, 0, 14 * side))
        x0 = 7 if side > 0 else -27
        m.box(wing, (x0, 23, -8), (20, 2, 2), scales(cracks=False, seed=20))
        m.box(wing, (x0, 23.5, -6), (20, 1, 18), membrane(7 * side, 20, -6, 18, 0.2))
        m.box(wing, (x0 + (2 if side > 0 else 4), 22.5, -6), (14, 1, 12), membrane(7 * side, 20, -6, 14, 0.3, dark=0.8, veins=False))
        for k, (fx, ln, ang) in enumerate([(13, 12, 10), (21, 12, 28)]):
            f = m.bone(f'wing_{s}_finger{k}', wing, pivot=(fx * side, 24.5, -6), rot=(0, ang * side, 0))
            m.box(f, (fx * side - 0.5, 24.5, -6), (1, 1, ln), scales(cracks=False, seed=22))
        tip = m.bone(f'wing_{s}_tip', wing, pivot=(27 * side, 24, -7), rot=(0, 0, -22 * side))
        tx0 = 27 if side > 0 else -45
        m.box(tip, (tx0, 23, -8), (18, 2, 2), scales(cracks=False, seed=21))
        m.box(tip, (tx0, 23.5, -6), (18, 1, 15), membrane(27 * side, 18, -6, 15, 0.85))
        f = m.bone(f'wing_{s}_finger2', tip, pivot=(29 * side, 24.5, -6), rot=(0, 40 * side, 0))
        m.box(f, (29 * side - 0.5, 24.5, -6), (1, 1, 9), scales(cracks=False, seed=23))
        m.box(tip, (27 * side - 1, 25, -9), (2, 2, 2), spine)
        m.box(tip, (45 * side - (1 if side > 0 else 0), 23, -9), (1, 2, 4), horn(-9, 4))
    # 꼬리 4마디 + 끝 칼날
    prev, z0 = 'body', 15
    for i, (w, h, ln) in enumerate([(9, 7, 10), (7, 6, 9), (6, 5, 9), (4, 4, 9), (3, 3, 8), (2, 2, 8)]):
        name = f'tail{i}'
        prev = m.bone(name, prev, pivot=(0, 18.5, z0), rot=(-8 if i == 0 else 4, 0, 0))
        m.box(prev, (-w / 2, 18.5 - h / 2, z0), (w, h, ln), scales(seed=30 + i))
        if i < 5:
            m.box(prev, (-0.5, 18.5 + h / 2, z0 + 3), (1, 2, 2), spine)
        z0 += ln
    def blade(t):
        x, y, z = t.p
        r = abs(x) + abs(z - (z0 + 1))
        if r > 4.5:
            return None
        if abs(x) < 0.6 and t.face in ('top', 'bottom'):
            return pick(GLOW, 0.5), True
        return pick(SCALE, 0.4 + (1.0 if r > 3.5 else 0) + tex_jitter(t, 7, 0.2)), False
    m.box(prev, (-4, 18, z0 - 4), (8, 1, 9), blade)
    return m
