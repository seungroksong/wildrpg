"""불꽃 여우 (펫). 암적색 털, 3단 큰 꼬리, 귀 끝 그을음. 꼬리 끝 불꽃과 눈동자만 주황 발광."""
from kit import fur, plain, glow, face, quad
from vox import Model

RED = '#a8442e'
CREAM = '#efe0c8'
FIRE = '#ffa040'


def build():
    m = Model('fire_fox', 'pets', seed=42)
    g = quad(m, {'body': fur(RED, 1), 'leg': fur('#3a2622', 2), 'head': face(fur(RED, 3), [(1, 2, 1, 1, FIRE, True)])},
             bw=5, bh=4, bl=9, lh=3, lw=2, head=(6, 5, 4), head_y=8.5, head_z=-4.5, leg_in=0)
    m.box('head', (-1.5, 6, -10.5), (3, 2, 2), fur(CREAM, 4))
    m.box('head', (-0.5, 7.5, -11), (1, 1, 1), plain('#1e1418'))
    for side in (-1, 1):
        x = side * 2 - (1 if side < 0 else 1) + (1 if side < 0 else 0)
        m.box('head', (side * 2 - 1, 11, -6), (2, 2, 1), fur(RED, 5))
        m.box('head', (side * 2 - 1, 13, -6), (2, 1, 1), plain('#2a1e1e'))
    m.box('body', (-2, 3, -4.5), (4, 1, 5), fur(CREAM, 6))
    prev, z = 'body', 4.5
    for i, (w, ln) in enumerate([(3, 3), (4, 4), (3, 3)]):
        prev = m.bone(f'tail{i}', prev, pivot=(0, 6, z), rot=(-25 if i == 0 else 10, 0, 0))
        m.box(prev, (-w / 2, 6 - w / 2, z), (w, w, ln), fur(RED if i < 2 else CREAM, 7 + i, 0.2 * i))
        z += ln
    m.box(prev, (-1, 5, z), (2, 2, 2), glow(FIRE))
    return m
