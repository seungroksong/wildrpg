"""황동 탐사 드론 (펫, 비행). 황동 팔면체 몸 + 돌아가는 구리 링 2개(orbit), 가운데 렌즈만 청록 발광."""
from kit import plate, glow, plain
from vox import Model

BRASS = '#c8a050'
COPPER = '#c06c3e'


def build():
    m = Model('brass_drone', 'pets', seed=43)
    body = m.bone('body', pivot=(0, 6, 0))
    for w, y, h in ((2, 1, 1), (4, 2, 1), (6, 3, 1), (8, 4, 3), (6, 7, 1), (4, 8, 1), (2, 9, 1)):
        m.box(body, (-w / 2, y, -w / 2), (w, h, w), plate(BRASS, w + y, rivet=False))
    m.box(body, (-2, 4, -4.5), (4, 3, 0.5), plain('#5a4a30'))
    m.box(body, (-1, 4.5, -5), (2, 2, 1), glow('#6ff0e0'))
    ring = m.bone('orbit', body, pivot=(0, 5.5, 0))
    for x, z, w, d in ((-5, -5, 10, 1), (-5, 4, 10, 1), (-5, -4, 1, 8), (4, -4, 1, 8)):
        m.box(ring, (x, 5, z), (w, 1, d), plate(COPPER, x + z, rivet=False))
    ring2 = m.bone('cap', body, pivot=(0, 5.5, 0), rot=(0, 0, 70))
    for y, z, h, d in ((0, -4, 1, 8), (10, -4, 1, 8), (1, -4, 9, 1), (1, 3, 9, 1)):
        m.box(ring2, (-0.5, 0.5 + y, z), (1, h, d), plate(COPPER, y + z + 9, rivet=False))
    return m
