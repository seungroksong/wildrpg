"""어깨 위 아기 비룡 (펫, 비행). 성운 은백 + 일식 흑요석 투톤 미니 비룡, 등 지느러미와 뿔 끝만 보라·금빛 발광."""
from kit import plain, glow, face, plate
from vox import Model

SILVER = '#c8ccd8'
OBS = '#2c2436'


def build():
    m = Model('baby_wyvern', 'pets', seed=44)
    body = m.bone('body', pivot=(0, 5, 0))
    m.box(body, (-2.5, 3, -3), (5, 5, 6), plate(SILVER, 1, rivet=False))
    m.box(body, (-2, 2.5, -2.5), (4, 1, 5), plain(OBS, 0.3))
    for z, c in ((-2, '#b880f0'), (0, '#e8c060'), (2, '#b880f0')):
        m.box(body, (-0.5, 8, z), (1, 1, 1), glow(c))
    head = m.bone('head', body, pivot=(0, 7, -3))
    m.box(head, (-2.5, 6, -8), (5, 4, 5), face(plate(SILVER, 2, rivet=False), [(0.5, 1, 1, 1, '#b880f0', True)]))
    m.box(head, (-1.5, 6, -10), (3, 2, 2), plain(OBS))
    for side in (-1, 1):
        m.box(head, (side * 1.5 - 0.5, 10, -5), (1, 2, 1), plain(OBS))
        m.box(head, (side * 1.5 - 0.5, 12, -5), (1, 1, 1), glow('#e8c060'))
        w = m.bone(f'wing_{"l" if side > 0 else "r"}', body, pivot=(side * 2.5, 7, -1), rot=(0, 0, 20 * side))
        m.box(w, (side * 2.5 - (0 if side > 0 else 6), 7, -1), (6, 1, 4), plain(OBS, 0.2))
        m.box(body, (side * 1.5 - 0.5, 0, -2), (1, 3, 2), plain(OBS))
    prev, z = 'body', 3
    for i, (w, ln) in enumerate([(3, 3), (2, 3), (1, 3)]):
        prev = m.bone(f'tail{i}', prev, pivot=(0, 5, z))
        m.box(prev, (-w / 2, 5 - w / 2, z), (w, w, ln), plate(SILVER if i % 2 == 0 else OBS, 3 + i, rivet=False))
        z += ln
    return m
