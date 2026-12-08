"""폭풍 그리폰 (비행 탈것). 매 머리 + 사자 뒷몸, 황동·산화 구리 흉갑, 3단 깃털 날개. 깃털 끝선과 부리 무늬만 번개 청백색 발광."""
from kit import fur, plain, plate, glow, face, saddle, R
from paint import pick, form, tex_jitter
from vox import Model

FEATHER = R('#c8b890')
DARKF = R('#6a5a44')
LION = '#c89858'
BOLT = '#d8f6ff'
VERD = '#5fae9c'


def feathers(seed, lit_edge=False, bands=True):
    """깃털: 뒤로 갈수록 어두운 층, 가장자리 한 줄은 번개색."""
    def m(t):
        if lit_edge and t.face not in ('top', 'bottom') and t.fy == t.fh - 1 and t.fx % 3 != 2:
            return pick(R(BOLT), 0.2), True
        band = bands and ((t.fx // 3 + t.fy) % 2 if t.face in ('top', 'bottom') else t.fy % 3 == 0)
        return pick(FEATHER if not band else DARKF, form(t, 0.6, 0.5, 0.3) + tex_jitter(t, seed, 0.25)), False
    return m


def build():
    m = Model('storm_griffon', 'mounts', seed=40, scale=1.3)
    body = m.bone('body', pivot=(0, 18, 0))
    m.box(body, (-7, 12, -11), (14, 12, 12), feathers(1, bands=False))
    m.box(body, (-6.5, 12, 1), (13, 11, 12), fur(LION, 2))
    m.box(body, (-7.5, 13, -12), (15, 8, 6), plate(VERD, 3))  # 흉갑
    m.box(body, (-2, 15, -12.5), (4, 3, 1), plate('#c8a050', 4, rivet=False))
    saddle(m, body, 24, -5, 10, 9, leather='#5a3a2a', trim_c='#c8a050')
    head = m.bone('head', body, pivot=(0, 22, -10))
    m.box(head, (-4.5, 20, -20), (9, 9, 9), face(feathers(5, bands=False), [(2, 3, 2, 2, BOLT, True)]))
    m.box(head, (-2, 21, -24), (4, 5, 4), plate('#e0c060', 6, rivet=False))
    m.box(head, (-1.5, 19, -25), (3, 3, 2), plate('#e0c060', 7, rivet=False))
    m.box(head, (-0.5, 23, -24.5), (1, 2, 1), glow(BOLT))
    m.box(head, (-3.5, 29, -16), (7, 2, 6), feathers(8, True))
    for side, s in ((-1, 'r'), (1, 'l')):
        x = side * 4.5
        leg = m.bone(f'leg_f{s}', body, pivot=(x, 14, -7))
        m.box(leg, (x - 2, 2, -9), (4, 12, 4), feathers(9, bands=False))
        m.box(leg, (x - 2.5, 0, -11), (5, 2, 5), plate('#e0c060', 10, rivet=False))
        leg = m.bone(f'leg_b{s}', body, pivot=(x, 16, 8))
        m.box(leg, (x - 2.5, 4, 5), (5, 12, 6), fur(LION, 11))
        m.box(leg, (x - 2.5, 0, 4), (5, 4, 5), fur(LION, 12, -0.3))
        wing = m.bone(f'wing_{s}', body, pivot=(7 * side, 23, -6), rot=(0, 0, 14 * side))
        x0 = 7 if side > 0 else -25
        m.box(wing, (x0, 22.5, -8), (18, 2, 4), feathers(20))
        m.box(wing, (x0, 23, -4), (18, 1, 12), feathers(21, True))
        tip = m.bone(f'wing_{s}_tip', wing, pivot=(25 * side, 23.5, -7), rot=(0, 0, -20 * side))
        tx0 = 25 if side > 0 else -41
        m.box(tip, (tx0, 23, -8), (16, 1.5, 3), feathers(22))
        m.box(tip, (tx0, 23.25, -5), (16, 1, 9), feathers(23, True))
    t0 = m.bone('tail0', body, pivot=(0, 20, 13), rot=(-10, 0, 0))
    m.box(t0, (-1, 19, 13), (2, 2, 10), fur(LION, 24))
    t1 = m.bone('tail1', t0, pivot=(0, 20, 23))
    m.box(t1, (-2, 18.5, 22), (4, 3, 4), feathers(25, True))
    return m
