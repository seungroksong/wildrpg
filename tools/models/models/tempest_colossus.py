"""적란운의 폭풍 거신 (보스, 골렘 뼈대, 크기 2.4). 산화 구리 판금, 양어깨 피뢰침 뿔, 구리 틈새가 청백색으로 빛남."""
from kit import plate, glow, seams, face, plain, Scaled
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
    cage = s.bone('core', chest, (0, 29, -7), (0, 0, 45))
    s.box(cage, (-4, 25, -7.7), (8, 8, 2), plate('#54475a', 14, rivet=False))
    s.box(cage, (-2.8, 26.2, -8.4), (6, 6, 2), plate('#a96e50', 15, rivet=False))
    s.box(cage, (-1.6, 27.4, -8.95), (3, 3, 1), glow(BOLT, -.1))
    for side in (-1, 1):
        for i in range(3):
            x = side * (8.4 + i * .45)
            s.box(chest, (x - 2.3, 23 + i * 3.9, -6.8 - i * .18), (5, 3, 3), copper(17 + i, .25))
        s.box(chest, (side * 8 - 3.5, 23, 7.5), (7, 14, 4), copper(20, -.15))
        for y in (25, 29, 33):
            s.box(chest, (side * 8 - 2.5, y, 11.1), (5, 1, 1), plate('#75615d', 21, rivet=False))
    head = s.bone('head', chest, pivot=(0, 36, -2))
    s.box(head, (-5, 34, -9), (10, 9, 9), face(copper(3), [(.2, 3, 3, 1, BOLT, True)]))
    s.box(head, (-6, 41, -10), (12, 2, 4), copper(4, .3))
    s.box(head, (-1.1, 36, -9.7), (2, 5, 1), plate('#ac7553', 22, rivet=False))
    for side in (-1, 1):
        s.box(head, (side * 4.2 - 1.1, 35.2, -9.5), (2, 2, 1), plate('#635257', 23, rivet=False))
    for side, n in ((-1, 'r'), (1, 'l')):
        leg = s.bone(f'leg_{n}', None, pivot=(side * 5, 15, 1))
        s.box(leg, (side * 5 - 3.6, 1, -2.8), (7, 14, 8), copper(5 + side))
        s.box(leg, (side * 5 - 4.4, 0, -5.5), (9, 4, 12), copper(27 + side))
        s.box(leg, (side * 5 - 2.6, 7.1, -4.15), (5, 5, 2), plate('#7b665c', 29, rivet=False))
        arm = s.bone(f'arm_{n}', chest, pivot=(side * 15, 34, 1))
        s.box(arm, (side * 15 - 6, 29, -6), (12, 8, 13), copper(7 + side, 0.3))
        s.box(arm, (side * 15 - 4, 6, -4), (8, 24, 8), copper(9 + side))
        s.box(arm, (side * 15 - 5, 0, -5), (10, 8, 10), copper(11 + side, -0.2))
        x = side * 15
        rod = s.bone(f'rod_{n}', arm, (x, 37, -1), (4, 0, -14 * side))
        s.box(rod, (x - 2.5, 36.8, -3.3), (5, 3, 5), plate('#79503a', 30, rivet=False))
        s.box(rod, (x - 1.05, 39, -2), (2, 9, 2), plate('#b8764d', 31, rivet=False))
        for y, w in ((40, 4), (43, 3), (46, 3)):
            s.box(rod, (x - w / 2, y, -1 - w / 2), (w, 1, w), plain('#caa879'))
        s.box(rod, (x - .55, 47.8, -1.45), (1, 2, 1), glow(BOLT, .14))
        s.box(arm, (x - 4, 18, -5), (8, 4, 2), plate('#83594a', 32))
        s.box(arm, (x - 3, 7.4, -5.7), (6, 6, 2), copper(33, .3))
    return m
