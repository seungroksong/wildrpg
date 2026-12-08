"""서리 사슴 (탈것). 날렵한 흰 사슴, 반투명 빙하 수정 뿔이 여러 갈래로. 뿔 끝 결정과 눈동자만 청록 발광."""
from kit import fur, plain, glow, face, quad, saddle
from vox import Model

WHITE = '#e6ecf0'
ICE = '#9fe0f0'
TEAL = '#7ff0e0'


def build():
    m = Model('frost_deer', 'mounts', seed=33)
    g = quad(m, {'body': fur(WHITE, 1), 'leg': fur(WHITE, 2, -0.2), 'head': face(fur(WHITE, 3), [(2, 2, 1, 1, TEAL, True)]),
                 'neck': fur(WHITE, 4, 0.2)}, bw=9, bh=9, bl=20, lh=13, lw=3, head=(6, 6, 10), head_y=28, head_z=-7, neck=(5, 6))
    top = g['top']
    m.box('body', (-5, 12.5, -6), (10, 1, 12), fur('#b8c6d0', 5))
    m.box('head', (-1.5, 26, -18), (3, 2, 1), plain('#3a3a44'))
    # 뿔: 양쪽으로 여러 마디
    for side in (-1, 1):
        x = side * 2 - (1 if side < 0 else 0)
        m.box('head', (x, 31, -12), (1, 5, 1), plain(ICE, 0.3))
        m.box('head', (x + (1 if side > 0 else -4), 35, -12), (4, 1, 1), plain(ICE, 0.4))
        m.box('head', (x + (4 if side > 0 else -4), 36, -12), (1, 4, 1), plain(ICE, 0.5))
        m.box('head', (x + (2 if side > 0 else -2), 36, -13), (1, 3, 1), plain(ICE, 0.5))
        m.box('head', (x + (4 if side > 0 else -4), 40, -12), (1, 1, 1), glow(TEAL))
        m.box('head', (x + (2 if side > 0 else -2), 39, -13), (1, 1, 1), glow(TEAL))
        m.box('head', (x + (5 if side > 0 else -6), 31, -10), (2, 1, 1), plain(WHITE))
    saddle(m, 'body', top, -4, 8, 8, leather='#4a6a8a', trim_c='#d8e4f0')
    t0 = m.bone('tail0', 'body', pivot=(0, top - 1, 10), rot=(-40, 0, 0))
    m.box(t0, (-1.5, top - 2, 10), (3, 2, 3), fur(WHITE, 6, 0.5))
    return m
