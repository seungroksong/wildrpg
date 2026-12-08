"""펭귄 썰매 (탈것). 빨간 목도리 펭귄 두 마리가 끄는 가문비나무·황동 썰매. 썰매 앞 작은 랜턴만 주황 발광."""
from kit import plain, wood, glow, face, plate
from vox import Model

SPRUCE = '#5a3e26'
BRASS = '#c8a050'


def build():
    m = Model('penguin_sled', 'mounts', seed=39)
    body = m.bone('body', pivot=(0, 6, 4))
    # 썰매 날 + 바닥 + 의자
    for side in (-1, 1):
        m.box(body, (side * 6 - 0.5, 0, -6), (1, 1, 20), plate(BRASS, 1 + side, rivet=False))
        m.box(body, (side * 6 - 0.5, 1, -7), (1, 3, 1), plate(BRASS, 3, rivet=False))
        for z in (-2, 6, 12):
            m.box(body, (side * 6 - 0.5, 1, z), (1, 4, 1), wood(SPRUCE, 4))
    m.box(body, (-7, 5, -6), (14, 2, 20), wood(SPRUCE, 5))
    m.box(body, (-7, 7, -6), (1, 4, 20), wood(SPRUCE, 6))
    m.box(body, (6, 7, -6), (1, 4, 20), wood(SPRUCE, 7))
    m.box(body, (-7, 7, 13), (14, 12, 1), wood(SPRUCE, 8))
    m.box(body, (-6, 7, 0), (12, 13, 13), plain('#a83a3a', -0.6))
    m.box(body, (-6, 20, 0), (12, 1, 13), plain('#c84848'))
    m.box(body, (-7, 7, -6), (14, 6, 1), wood(SPRUCE, 9))
    m.box(body, (-1, 13, -7), (2, 3, 2), glow('#ffa040'))
    # 펭귄 두 마리 (각자 다리 → 걷기)
    for side, s in ((-1, 'r'), (1, 'l')):
        x = side * 4
        p = m.bone(f'leg_{s}', None, pivot=(x, 10, -14))
        m.box(p, (x - 2.5, 1, -16.5), (5, 9, 5), face(plain('#2a2a34'), [(0.5, 2, 1, 1, '#f0f0f0', False)]))
        m.box(p, (x - 2, 2, -17), (4, 6, 1), plain('#f0ece4'))
        m.box(p, (x - 0.5, 7, -18), (1, 1, 1), plain('#f0a030'))
        m.box(p, (x - 3, 6, -16.5), (6, 1, 5), plain('#c83a3a'))
        m.box(p, (x - 2, 0, -17.5), (4, 1, 3), plain('#f0a030'))
        m.box(body, (x - 0.5, 4, -12), (1, 1, 6), plain('#6a4a2a'))
    return m
