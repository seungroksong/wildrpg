"""화염 갈기 말 (탈것). 검은 현무암 몸, 겹친 판 갈기·꼬리, 갈기 끝과 발굽만 용암 주황 발광."""
from kit import rock, seams, glow, face, plain, quad, saddle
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
    # 갈기: 목 위로 솟은 판 + 끝은 발광
    for i, z in enumerate((-15, -12, -9)):
        m.box('head', (-0.5, 24 + i * -1.5, z), (1, 7, 3), plain('#1e1a22'))
        m.box('head', (-0.5, 31 - i * 1.5, z), (1, 2, 3), glow(LAVA))
    saddle(m, 'body', top, -5, 10, 9, leather='#5a2a1e')
    t0 = m.bone('tail0', 'body', pivot=(0, top - 1, 11))
    m.box(t0, (-1.5, top - 3, 10), (3, 3, 5), plain('#1e1a22'))
    t1 = m.bone('tail1', t0, pivot=(0, top - 2, 14))
    m.box(t1, (-1.5, top - 10, 13), (3, 8, 3), plain('#1e1a22'))
    m.box(t1, (-1.5, top - 13, 13), (3, 3, 3), glow(LAVA, -0.1))
    return m
