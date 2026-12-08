"""아기 고래 (펫, 둥실). 파스텔 하늘색 통통 고래, 배는 크림 줄무늬, 숨구멍 물방울만 맑은 청색."""
from kit import plain, glow, face, stripes
from vox import Model

SKY = '#8ec4e8'
CREAM = '#f2e8d0'


def build():
    m = Model('baby_whale', 'pets', seed=46)
    body = m.bone('body', pivot=(0, 5, 0))
    m.box(body, (-4, 2, -6), (8, 7, 11), face(plain(SKY, 0.2), [(2.5, 2, 1, 1, '#2a3040', False)]))
    m.box(body, (-3.5, 1.5, -5.5), (7, 1, 9), stripes(plain(CREAM), '#d8ccb0', 2, 2))
    m.box(body, (-0.5, 9, -3), (1, 1, 1), glow('#9ff0ff', 0))
    m.box(body, (-1, 10, -3.5), (2, 1, 2), glow('#cff8ff', 0.2))
    for side, s in ((-1, 'r'), (1, 'l')):
        f = m.bone(f'wing_{s}', body, pivot=(side * 4, 4, -2), rot=(0, 0, -20 * side))
        m.box(f, (side * 4 - (0 if side > 0 else 3), 3.5, -3), (3, 1, 3), plain(SKY, -0.2))
    t0 = m.bone('tail0', body, pivot=(0, 5, 5))
    m.box(t0, (-2, 4, 5), (4, 3, 4), plain(SKY))
    t1 = m.bone('tail1', t0, pivot=(0, 5.5, 9))
    m.box(t1, (-4, 5, 8.5), (8, 1, 3), plain(SKY, -0.2))
    return m
