"""꿀벌 곰 (탈것). 꿀빛 털에 갈색 줄무늬, 등에 작은 벌 날개(빠른 날갯짓)와 꿀단지 배낭. 꿀 방울만 은은한 금빛."""
from kit import fur, plain, glow, face, quad, saddle, plate
from vox import Model

HONEY = '#d8a040'
BROWN = '#5a3a24'


def build():
    m = Model('bee_bear', 'mounts', seed=38)
    g = quad(m, {'body': fur(HONEY, 1, stripe=BROWN, period=6), 'leg': fur(BROWN, 2), 'head': face(fur(HONEY, 3), [(2, 3, 1, 1, '#1e1418', False)])},
             bw=14, bh=11, bl=20, lh=10, lw=5, head=(10, 9, 8), head_y=20, head_z=-9, leg_in=0)
    top = g['top']
    m.box('head', (-2.5, 15.5, -18), (5, 4, 2), fur('#e8c890', 4))
    m.box('head', (-1, 18, -18.5), (2, 1, 1), plain('#1e1418'))
    for side in (-1, 1):
        m.box('head', (side * 4 - 1.5, 24, -13), (3, 3, 2), fur(BROWN, 5))
    saddle(m, 'body', top, -7, 10, 8, leather='#7a4a2a')
    # 꿀단지 배낭
    m.box('body', (-3.5, top, 2), (7, 7, 6), plate('#c88a3a', 6, rivet=False))
    m.box('body', (-2.5, top + 7, 3), (5, 2, 4), plain('#f0d8a0'))
    m.box('body', (-1, top + 5, 1.5), (2, 2, 1), glow('#ffd860', -0.3))
    # 벌 날개
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'wing_{s}', 'body', pivot=(side * 4, top + 1, -1), rot=(0, 0, 25 * side))
        m.box(w, (side * 4 - (0 if side > 0 else 7), top + 1, -3), (7, 1, 5), plain('#e0f0f8', 0.6))
    return m
