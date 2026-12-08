"""적란운의 폭풍 거신 (보스, 골렘 뼈대, 크기 2.4). 산화 구리 판금, 양어깨 피뢰침 뿔, 구리 틈새가 청백색으로 빛남."""
from kit import plate, glow, seams, face, Scaled
from paint import pick, vnoise, form, tex_jitter
from kit import R
from vox import Model

VERD = R('#5fae9c')
COPPER = R('#c06c3e')
BOLT = '#d8f6ff'
K = 2.4  # 골렘 크기로 설계 → 실제 크기 픽셀 (도트 크기 유지)


def copper(seed, lv=0):
    """녹청 구리 판: 군데군데 원래 구리색이 드러남 + 리벳 + 빛나는 틈."""
    def base(t):
        x = lv + form(t, 0.9, 0.8, 0.5) + tex_jitter(t, seed, 0.2)
        if t.face not in ('top', 'bottom') and t.fw > 8 and t.fh > 8 and t.fx % 8 == 3 and t.fy % 8 == 3:
            return pick(COPPER, 1.0), False
        if vnoise(t.p, 5, seed) > 0.68:
            return pick(COPPER, x), False
        return pick(VERD, x + (vnoise(t.p, 2, seed + 1) - 0.5)), False
    return seams(base, BOLT, seed, 0.15, 9)


def build():
    m = Model('tempest_colossus', 'bosses', seed=18, scale=1 / 2.4)
    s = Scaled(m, K)
    body = s.bone('body', pivot=(0, 16, 1))
    s.box(body, (-8, 13, -3), (16, 6, 9), copper(1, -0.3))
    chest = s.bone('chest', body, pivot=(0, 23, 1), rot=(-6, 0, 0))
    s.box(chest, (-12, 19, -6), (24, 17, 14), copper(2))
    s.box(chest, (-4, 26, -6.6), (8, 6, 1), glow(BOLT, -0.2))
    head = s.bone('head', chest, pivot=(0, 36, -2))
    s.box(head, (-5, 34, -9), (10, 9, 9), face(copper(3), [(1, 8, 4, 2, BOLT, True)]))
    s.box(head, (-6, 41, -10), (12, 2, 4), copper(4, 0.3))
    for side, n in ((-1, 'r'), (1, 'l')):
        leg = s.bone(f'leg_{n}', None, pivot=(side * 5, 15, 1))
        s.box(leg, (side * 5 - 4, 0, -3), (8, 15, 8), copper(5 + side))
        arm = s.bone(f'arm_{n}', chest, pivot=(side * 15, 34, 1))
        s.box(arm, (side * 15 - 6, 29, -6), (12, 8, 13), copper(7 + side, 0.3))
        s.box(arm, (side * 15 - 4, 6, -4), (8, 24, 8), copper(9 + side))
        s.box(arm, (side * 15 - 5, 0, -5), (10, 8, 10), copper(11 + side, -0.2))
        # 피뢰침 뿔
        s.box(arm, (side * 15 - 1, 37, -1), (2, 10, 2), plate('#c47a44', 13, rivet=False))
        s.box(arm, (side * 15 - 1.5, 46, -1.5), (3, 2, 3), glow(BOLT))
    return m
