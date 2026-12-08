"""화염 갈기 말 (탈것). 검은 현무암 몸, 겹친 판 갈기·꼬리, 갈기 끝과 발굽만 용암 주황 발광."""
from kit import rock, seams, glow, face, plain, quad, saddle, plate, trim
from vox import Model

BASALT = '#34303a'
LAVA = '#ff8a3a'


def build():
    m = Model('flame_horse', 'mounts', seed=32)
    body = seams(rock(BASALT, 1, 3.5), LAVA, 1, 0.05)
    g = quad(m, {'body': body, 'leg': rock(BASALT, 2, 3.0), 'head': face(rock(BASALT, 3, 3.0), [(2, 2, 1, 1, LAVA, True)]),
                 'neck': rock(BASALT, 4, 3.5)}, bw=10, bh=10, bl=22, lh=12, lw=4, head=(6, 6, 12), head_y=27, head_z=-8, neck=(6, 7))
    top = g['top']
    for n, sx, sz in (('fl', 1, -1), ('fr', -1, -1), ('bl', 1, 1), ('br', -1, 1)):
        x, z = sx * 2.5, sz * 8.5
        m.box(f'leg_{n}', (x - 2.5, 0, z - 2.5), (5, 2, 5), glow(LAVA, -0.2))
    # 불꽃 갈기: 목덜미를 따라 높낮이가 엇갈린 불꽃 혀 7개 (밑동 진홍 → 주황 → 노란 끝, 모두 발광)
    for i in range(7):
        z = -17 + i * 2.2
        h = (6, 8, 5, 9, 6, 8, 5)[i]
        y0 = 30 - i * 0.9
        m.box('head', (-0.5, y0 - 1, z), (1, 2, 2), glow('#c8321e', -0.3))
        m.box('head', (-0.5, y0 + 1, z + 0.5), (1, h - 3, 2), plain(LAVA, 0.4))
        m.box('head', (-0.5, y0 + h - 2, z + 1), (1, 2, 1), glow('#ffe27a', 0.5))
    # 앞머리 불꽃
    m.box('head', (-1, 30, -19), (2, 3, 2), glow(LAVA, 0.2))
    saddle(m, 'body', top, -5, 10, 9, leather='#5a2a1e')
    # 불꽃 꼬리: 굵은 밑동에서 갈라지는 불꽃 3줄기
    t0 = m.bone('tail0', 'body', pivot=(0, top - 1, 11), rot=(-20, 0, 0))
    m.box(t0, (-1.5, top - 3, 10), (3, 3, 5), plain('#1e1a22'))
    t1 = m.bone('tail1', t0, pivot=(0, top - 2, 14))
    for dx, h, c in ((-1.5, 9, LAVA), (0, 12, '#ffb040'), (1.5, 8, LAVA)):
        m.box(t1, (dx - 1, top - 2 - h, 14), (2, h, 2), plain(c, 0.3))
        m.box(t1, (dx - 0.5, top - 4 - h, 14.5), (1, 2, 1), glow('#ffe27a', 0.5))
    # 갑옷 (갑옷을 입히면 보임): 흑요석 판 + 금테 — 가슴판, 옆 판, 엉덩이 덮개, 얼굴 가리개와 이마 뿔
    arm = m.bone('armor', 'body', pivot=(0, 17, 0))
    m.box(arm, (-5.5, 13, -11.5), (11, 8, 1), trim(plate('#2a2232', 40), '#d8a83a'))
    for side in (-1, 1):
        m.box(arm, (side * 5 - (1 if side < 0 else 0), 13, -8), (1, 8, 16), trim(plate('#2a2232', 41 + side), '#d8a83a'))
    m.box(arm, (-5.5, top, 4), (11, 1, 7), plate('#2a2232', 44, rivet=False))
    ah = m.bone('armor_head', 'head', pivot=(0, 27, -14))
    m.box(ah, (-3.5, 25, -20.5), (7, 5, 1), trim(plate('#2a2232', 45, rivet=False), '#d8a83a'))
    m.box(ah, (-0.5, 30, -20), (1, 4, 1), plain('#d8a83a', 0.5))
    m.box(ah, (-1.5, 27, -21), (3, 1, 1), glow(LAVA, 0))
    return m
