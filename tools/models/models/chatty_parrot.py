"""수다쟁이 앵무 (펫, 비행). 산호·노랑·민트 3색 깃털, 머리에 작은 탐험가 고글. 발광 없음."""
from kit import plain, face, plate
from vox import Model

CORAL = '#e8705a'
YELLOW = '#f0c850'
MINT = '#70d0b0'


def build():
    m = Model('chatty_parrot', 'pets', seed=48)
    body = m.bone('body', pivot=(0, 6, 0))
    m.box(body, (-2, 3, -2), (4, 6, 4), plain(CORAL, 0, j=0.3))
    m.box(body, (-1.5, 3, -2.5), (3, 4, 1), plain(YELLOW))
    head = m.bone('head', body, pivot=(0, 9, -1))
    m.box(head, (-2, 9, -3.5), (4, 4, 4), face(plain(CORAL, 0.3), [(1, 1, 1, 1, '#1e1a20', False)]))
    m.box(head, (-0.5, 9.5, -5), (1, 2, 2), plain('#3a3440', 0.4))
    m.box(head, (-2.5, 11.5, -3.8), (5, 1, 1), plain('#6a4a2a'))
    for x in (-2, 0.5):
        m.box(head, (x, 11.5, -4), (1.5, 1, 1), plate('#a8d8f0', 3, rivet=False))
    m.box(head, (-1, 13, -2), (2, 1, 3), plain(MINT, 0.3))
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'wing_{s}', body, pivot=(side * 2, 8, -1), rot=(0, 0, 8 * side))
        m.box(w, (side * 2 - (0 if side > 0 else 1), 3, -1.5), (1, 5, 4), plain(MINT, 0, j=0.3))
        m.box(body, (side * 1 - 0.5, 1, -1), (1, 2, 1), plain('#3a3440'))
    t = m.bone('tail0', body, pivot=(0, 4, 2))
    m.box(t, (-1, 0, 2), (2, 5, 1), plain(YELLOW, -0.2))
    m.box(t, (-1, -2, 2), (2, 2, 1), plain(MINT, -0.2))
    return m
