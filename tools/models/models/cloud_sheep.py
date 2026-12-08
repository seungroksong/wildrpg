"""구름 양 (탈것). 크림색 양털 덩어리가 겹겹이 부푼 실루엣, 파스텔 리본 안장. 발광 없음."""
from kit import fur, plain, face, quad, saddle
from vox import Model

WOOL = '#f2ead8'
SKIN = '#b8a898'


def build():
    m = Model('cloud_sheep', 'mounts', seed=35)
    g = quad(m, {'body': fur(WOOL, 1, 0.3), 'leg': plain(SKIN), 'head': face(plain(SKIN), [(1, 2, 1, 2, '#3a3440', False)])},
             bw=13, bh=10, bl=18, lh=11, lw=3, head=(6, 6, 6), head_y=21, head_z=-9)
    top = g['top']
    # 부푼 털 덩어리
    for x, y, z, w, h, d in ((-8, 13, -6, 2, 6, 10), (6, 13, -6, 2, 6, 10), (-5, top, 3, 10, 2, 6), (-6, 12, -10, 12, 8, 2),
                             (-5, 12, 9, 10, 7, 2), (-4, top - 1, -11, 8, 3, 3)):
        m.box('body', (x, y, z), (w, h, d), fur(WOOL, x + z, 0.5))
    m.box('head', (-4, 23, -14), (8, 3, 4), fur(WOOL, 6, 0.6))
    for side in (-1, 1):
        m.box('head', (side * 3 - (2 if side < 0 else 0) + side * 0.5, 21, -12), (2, 1, 2), plain(SKIN, -0.3))
    saddle(m, 'body', top, -6, 9, 8, leather='#e8a8c0', trim_c='#a8d8f0')
    return m
