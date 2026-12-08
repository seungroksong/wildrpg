"""통통 개구리 (탈것). 크게 키운 개구리 비율, 연잎 모자·꽃 안장, 볼록한 목주머니(core 로 부풂). 발광 없음."""
from kit import plain, face
from vox import Model

GREEN = '#7ab85a'
CREAM = '#e8e0b0'


def build():
    m = Model('chubby_frog', 'mounts', seed=37)
    body = m.bone('body', pivot=(0, 10, 0))
    m.box(body, (-9, 4, -10), (18, 16, 20), plain(GREEN, 0, j=0.3))
    m.box(body, (-8, 3, -9), (16, 1, 17), plain(CREAM))
    hd = m.bone('head', body, pivot=(0, 16, -8))
    m.box(hd, (-9, 12, -14), (18, 8, 6), face(plain(GREEN, 0.2), [(6, 6, 3, 1, '#3a2a20', False)]))
    for side in (-1, 1):
        m.box(hd, (side * 5.5 - 2.5, 20, -14), (5, 4, 5), face(plain(GREEN, 0.3), [(-1, 1, 2, 2, '#2a2228', False)]))
    sac = m.bone('core', hd, pivot=(0, 11, -12))
    m.box(sac, (-5, 9, -15), (10, 4, 5), plain(CREAM, 0.4))
    # 연잎 모자
    m.box(hd, (-5, 24, -13), (10, 1, 8), plain('#4a8a3a', 0.2))
    m.box(hd, (-1, 25, -10), (2, 2, 2), plain('#f0a0c0', 0.3))
    # 꽃 안장
    m.box(body, (-5, 20, -2), (10, 1, 8), plain('#e8a0b8'))
    m.box(body, (-4, 21, 5), (8, 2, 1), plain('#f0c8d8'))
    for side, s in ((-1, 'r'), (1, 'l')):
        x = side * 7
        leg = m.bone(f'leg_f{s}', None, pivot=(x, 6, -8))
        m.box(leg, (x - 2, 0, -10), (4, 6, 4), plain(GREEN, 0.1))
        m.box(leg, (x - 3, 0, -12), (6, 1, 4), plain(GREEN, 0.3))
        leg = m.bone(f'leg_b{s}', None, pivot=(x + side * 2, 8, 6))
        m.box(leg, (x + side * 2 - 3, 0, 2), (6, 9, 9), plain(GREEN, -0.1))
        m.box(leg, (x + side * 2 - 3, 0, -2), (6, 1, 5), plain(GREEN, 0.3))
    return m
