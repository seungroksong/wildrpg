"""포자 친구 (펫). 빨간 점박이 버섯 갓, 크림색 몸, 반짝이는 눈과 볼터치, 민트 잎 목도리, 짧은 다리."""
from paint import ramp, pick, form, tex_jitter, vnoise, hx
from vox import Model

CAP = ramp('#d65a4e', spread=0.17, hue=0.04)
SPOT = ramp('#f4e8cc', spread=0.1)
CREAM = ramp('#efdfc0', spread=0.13)
GILL = ramp('#c9a684', spread=0.15)
LEAF = ramp('#86c387', spread=0.16)
FOOT = ramp('#d3b68f', spread=0.14)
EYE = hx('#2e2338')
BLUSH = hx('#f4a3a8')
MOUTH = hx('#c46a72')

# 갓 위 점 (작성 좌표, 반지름)
SPOTS = [((-4, 14, -5), 1.6), ((3, 15, -4), 1.4), ((5, 12, 3), 1.5), ((-5, 12, 4), 1.4), ((0, 17, 1), 1.3),
         ((-6.5, 12, -1), 1.2), ((6.5, 12.5, -2), 1.1), ((1, 13, 6.5), 1.3), ((-1, 13, -7), 1.4)]


def cap(t):
    x, y, z = t.p
    for (sx, sy, sz), r in SPOTS:
        if (x - sx) ** 2 + (y - sy) ** 2 + (z - sz) ** 2 < r * r:
            return pick(SPOT, 0.4 + (0.5 if t.face == 'top' else 0)), False
    lv = form(t, 0.7, 0.35, 0.3) + tex_jitter(t, 1, 0.2) + (vnoise(t.p, 3, 2) - 0.5) * 0.6
    return pick(CAP, lv), False


def gills(t):
    if t.face == 'bottom':
        lv = 0 if (int(t.p[0] + 20) + int(t.p[2] + 20)) % 2 else -0.8
        return pick(GILL, lv), False
    return pick(GILL, form(t, 0.5, 0.5, 0)), False


def body(t):
    if t.face == 'front':
        fx, fy = t.fx, t.fy
        if fy in (2, 3) and fx in (2, 5):
            return EYE, False
        if fy == 4 and fx in (1, 6):
            return BLUSH, False
        if fy == 4 and fx in (3, 4):
            return MOUTH, False
    lv = form(t, 0.5, 0.6, 0.3) + tex_jitter(t, 3, 0.2) - 0.6 * (t.p[1] < 4)
    return pick(CREAM, lv), False


def leaf(t):
    return pick(LEAF, form(t, 0.8, 0.6, 0.3) + tex_jitter(t, 4, 0.4)), False


def foot(t):
    return pick(FOOT, form(t, 0.5, 0.7, 0.3) + tex_jitter(t, 5, 0.2)), False


def build():
    m = Model('spore_buddy', 'pets', seed=7)
    b = m.bone('body', pivot=(0, 3, 0))
    m.box(b, (-4, 2, -3.5), (8, 7, 7), body)
    m.box(b, (-5, 8, -4.5), (10, 1, 9), leaf)
    for x, z in ((-6, -5), (4, -5), (-6, 3), (4, 3)):
        m.box(b, (x, 8, z), (2, 1, 2), leaf)
    c = m.bone('cap', b, pivot=(0, 9, 0))
    m.box(c, (-6, 9, -6), (12, 1, 12), gills)
    # 모서리를 깎은 십자 모양으로 둥글게
    m.box(c, (-5, 10, -7), (10, 4, 14), cap)
    m.box(c, (-7, 10, -5), (2, 4, 10), cap)
    m.box(c, (5, 10, -5), (2, 4, 10), cap)
    m.box(c, (-4, 14, -5), (8, 2, 10), cap)
    m.box(c, (-5, 14, -4), (1, 2, 8), cap)
    m.box(c, (4, 14, -4), (1, 2, 8), cap)
    m.box(c, (-3, 16, -3), (6, 1, 6), cap)
    for side, s in ((-1, 'r'), (1, 'l')):
        arm = m.bone(f'arm_{s}', b, pivot=(4 * side, 7, 0), rot=(0, 0, -10 * side))
        m.box(arm, (4 if side > 0 else -6, 4, -1), (2, 3, 2), body)
        leg = m.bone(f'leg_{s}', b, pivot=(2 * side, 3, 0))
        m.box(leg, (1 if side > 0 else -4, 0, -1.5), (3, 3, 3), foot)
    return m
