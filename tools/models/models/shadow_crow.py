"""그림자 까마귀 (펫, 비행). 짙은 남흑색 층진 깃털, 스컬크 깃장식, 두 눈만 청록 1픽셀 발광."""
from kit import plain, glow, face, R
from paint import pick, form, tex_jitter
from vox import Model

INK = R('#2a2c40')
SCULK = '#2a6a72'


def feather(seed, lv=0):
    def m(t):
        band = t.fy % 2 == 0 if t.face not in ('top', 'bottom') else (t.fx + t.fy) % 3 == 0
        return pick(INK, lv + (0.5 if band else -0.2) + form(t, 0.6, 0.5, 0.3) + tex_jitter(t, seed, 0.2)), False
    return m


def build():
    m = Model('shadow_crow', 'pets', seed=41)
    body = m.bone('body', pivot=(0, 6, 0))
    m.box(body, (-2.5, 4, -3), (5, 5, 7), feather(1))
    head = m.bone('head', body, pivot=(0, 8, -3))
    m.box(head, (-2, 7, -7), (4, 4, 4), face(feather(2, 0.2), [(0.5, 1, 1, 1, '#6ff0e0', True)]))
    m.box(head, (-0.5, 8, -9), (1, 1, 2), plain('#3a3a44', 0.3))
    m.box(head, (-1, 11, -6), (2, 2, 1), plain(SCULK, 0.2))
    m.box(head, (-0.5, 13, -6), (1, 1, 1), plain(SCULK, 0.6))
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'wing_{s}', body, pivot=(side * 2.5, 8, -2), rot=(0, 0, 10 * side))
        m.box(w, (side * 2.5 - (0 if side > 0 else 7), 8, -2), (7, 1, 5), feather(3 + side, -0.2))
        tip = m.bone(f'wing_{s}_tip', w, pivot=(side * 9.5, 8.5, -2))
        m.box(tip, (side * 9.5 - (0 if side > 0 else 5), 8, -1.5), (5, 1, 4), feather(5 + side, -0.4))
        m.box(body, (side * 1 - 0.5, 1, -1), (1, 3, 1), plain('#3a3a44'))
    t = m.bone('tail0', body, pivot=(0, 7, 4))
    m.box(t, (-2, 6.5, 4), (4, 1, 4), feather(7, -0.3))
    return m
