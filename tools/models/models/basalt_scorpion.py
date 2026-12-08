"""현무암 용암 전갈 (보스, 거미 뼈대, 크기 2.2). 검은 현무암 마디 사이로 용암이 빛나고, 꼬리 끝 마그마 독침."""
from kit import rock, seams, glow, face, plain, plate
from vox import Model

BASALT = '#3d3638'
LAVA = '#ff7a24'


def shell(seed):
    return seams(rock(BASALT, seed, 3.5, lv=0.4), LAVA, seed, 0.2, 3.5)


def build():
    m = Model('basalt_scorpion', 'bosses', seed=12, scale=1 / 2.2)
    body = m.bone('body', pivot=(0, 14, 0))
    for i, (z0, w, h) in enumerate([(-20, 20, 11), (-9, 24, 12), (2, 22, 11), (12, 18, 10)]):
        m.box(body, (-w / 2, 9, z0), (w, h, 11 if i < 3 else 9), shell(i))
        m.box(body, (-w / 2 + 2, 9 + h, z0 + 1), (w - 4, 2, 9 if i < 3 else 7), shell(i + 10))
        for side in (-1, 1):
            x = side * (w / 2 - 2.5)
            ridge = m.bone(f'carapace_{i}_{side}', body, (x, 9 + h, z0 + 4), (11, 0, -16 * side))
            m.cbox(ridge, x, 9 + h, z0 + 4, (5, 3, 8), rock('#514750', 13 + i, 2.9))
        m.cbox(body, 0, 11 + h, z0 + 4, (2, 2, 5), plate('#70626a', 17 + i, rivet=False))
    m.box(body, (-8, 10, -27), (16, 8, 8), face(shell(20), [(2, 3, 2, 1, LAVA, True), (5, 2, 1, 1, LAVA, True)]))
    # 집게 (팔)
    for side, s in ((-1, 'r'), (1, 'l')):
        arm = m.bone(f'arm_{s}', body, pivot=(side * 8, 13, -22), rot=(0, -25 * side, 0))
        m.box(arm, (side * 8 - 3, 11, -38), (6, 5, 16), shell(30 + side))
        m.box(arm, (side * 8 - 5, 9, -50), (10, 8, 12), shell(32 + side))
        axis = side * 8
        m.cbox(arm, axis, 16.9, -44, (8, 2, 9), rock('#56494d', 34, 2.7))
        for outer in (-1, 1):
            x = axis + outer * 3.6
            jaw = m.bone(f'claw_{s}_{outer}', arm, (x, 12, -49.5), (0, 14 * outer, 0))
            m.cbox(jaw, x, 10, -53.5, (4, 4, 9), shell(36 + outer))
            m.cbox(jaw, x - outer * 1.05, 10.4, -59, (3, 3, 4), rock('#55434a', 38, 2.6))
            m.cbox(jaw, x - outer * 2.5, 10.7, -61.1, (2, 2, 2), plain('#9f6959'))
            m.cbox(jaw, x - outer * 2, 11.15, -55.5, (1, 2, 3), plain('#c35d3e', .2))
        # 다리 4쌍: 옆으로 뻗었다가 아래로
        for i, z in enumerate((-14, -5, 4, 12)):
            leg = m.bone(f'leg_{s}{i}', body, pivot=(side * 11, 13, z), rot=(0, (12 - i * 10) * side, 22 * side))
            x0 = 11 if side > 0 else -25
            m.box(leg, (x0, 12, z - 1.5), (14, 3, 3), shell(40 + i))
            low = m.bone(f'leg_{s}{i}_low', leg, pivot=(side * 24, 13, z), rot=(0, 0, -55 * side))
            m.box(low, (side * 24 - 1.5, 0, z - 1), (3, 14, 2), shell(50 + i))
    # 꼬리: 등 위로 말려 올라감 + 마그마 독침
    prev, z0 = body, 21
    for i, (w, ln, rx) in enumerate([(12, 9, 30), (10, 9, 35), (9, 9, 35), (8, 8, 35), (7, 8, 30), (6, 7, 30)]):
        prev = m.bone(f'tail{i}', prev, pivot=(0, 15, z0), rot=(-rx, 0, 0))
        m.box(prev, (-w / 2, 15 - w / 2 + 1, z0), (w, w - 1, ln), shell(60 + i))
        z0 += ln
    m.box(prev, (-3, 12, z0), (6, 6, 5), shell(73))
    m.box(prev, (-2, 12.6, z0 + 4.8), (4, 4, 4), plain('#b2553d'))
    barb = m.bone('stinger_barb', prev, (0, 14.2, z0 + 7.5), (31, 0, 0))
    m.box(barb, (-1.4, 13.1, z0 + 6.9), (3, 3, 4), glow(LAVA, -.15))
    m.box(barb, (-.6, 13.4, z0 + 10.55), (1, 2, 3), glow('#ffd36a', .2))
    return m
