"""솜뭉치 토끼 (펫). 동그란 크림색 몸, 축 처진 긴 귀, 목에 작은 밀짚 리본. 발광 없음."""
from kit import fur, plain, face
from vox import Model

CREAM = '#f0e6d4'


def build():
    m = Model('fluffy_bunny', 'pets', seed=45)
    body = m.bone('body', pivot=(0, 4, 0))
    m.box(body, (-3.5, 1, -2.5), (7, 6, 7), fur(CREAM, 1, 0.3))
    m.box(body, (-1.5, 3, 4.5), (3, 3, 2), fur('#fff8ec', 2, 0.6))
    head = m.bone('head', body, pivot=(0, 7, -2))
    m.box(head, (-3, 6, -6), (6, 5, 5), face(fur(CREAM, 3, 0.4), [(1, 2, 1, 1, '#2a2228', False)], mouth=(1, 3, '#d88a90', 1)))
    m.box(head, (-3.5, 6, -3), (7, 1, 2), plain('#d8b860', 0.2))
    m.box(head, (2.5, 6, -4), (2, 2, 1), plain('#d8b860', 0.4))
    for side, s in ((-1, 'r'), (1, 'l')):
        ear = m.bone(f'ear_{s}', head, pivot=(side * 2, 11, -3), rot=(-15, 0, 35 * side))
        m.box(ear, (side * 2 - 1, 11, -3.5), (2, 6, 1), fur(CREAM, 4 + side, 0.2))
        leg = m.bone(f'leg_{s}', None, pivot=(side * 2, 2, -1))
        m.box(leg, (side * 2 - 1, 0, -2.5), (2, 2, 3), fur(CREAM, 6, -0.2))
    return m
