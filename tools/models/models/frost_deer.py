"""서리 사슴 (탈것). 날렵한 흰 사슴, 반투명 빙하 수정 뿔이 여러 갈래로. 뿔 끝 결정과 눈동자만 청록 발광."""
from kit import fur, plain, glow, face, quad, saddle, trim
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
    # 빙하 수정 뿔: 위로 갈수록 밝아지는 얼음, 갈래 끝은 결정 + 발광. 큰 줄기 2단 + 앞 갈래 2 + 바깥 갈래 2
    def ice(lv):
        return plain(ICE, lv, j=0.35)
    for side in (-1, 1):
        sx = lambda x0, w: x0 if side > 0 else -x0 - w
        m.box('head', (sx(1.5, 1), 31, -11), (1, 5, 1), ice(0.0))
        m.box('head', (sx(2, 4), 35, -11), (4, 1, 1), ice(0.2))
        m.box('head', (sx(5, 1), 36, -11), (1, 6, 1), ice(0.4))
        m.box('head', (sx(5, 4), 41, -11), (4, 1, 1), ice(0.5))
        m.box('head', (sx(8, 1), 42, -11), (1, 4, 1), ice(0.7))
        m.box('head', (sx(7.5, 2), 46, -11.5), (2, 2, 2), glow(TEAL, 0.3))
        m.box('head', (sx(3, 1), 36, -12), (1, 4, 1), ice(0.4))
        m.box('head', (sx(2.5, 2), 40, -12.5), (2, 2, 2), glow(TEAL, 0.1))
        m.box('head', (sx(5, 1), 41, -12), (1, 3, 1), ice(0.6))
        m.box('head', (sx(4.5, 2), 44, -12.5), (2, 1, 2), glow('#d8fff8', 0.4))
        m.box('head', (sx(9, 3), 41, -10.5), (3, 1, 1), ice(0.6))
        m.box('head', (sx(11.5, 1), 41, -10.5), (1, 2, 1), glow(TEAL, 0.2))
        m.box('head', (sx(4.5, 2), 35, -11.5), (2, 2, 2), plain('#cdf4ff', 0.6))  # 갈래 마디 결정
        m.box('head', (sx(3, 2), 30, -10), (2, 1, 1), plain(WHITE))  # 귀
        # 어깨 얼음 결정 뭉치
        m.box('body', (sx(3.5, 2), top, -8), (2, 4, 2), ice(0.3))
        m.box('body', (sx(4.5, 1), top + 3, -9), (1, 3, 1), ice(0.6))
    # 다리 끝 서리 발굽
    for n, sx_, sz in (('fl', 1, -1), ('fr', -1, -1), ('bl', 1, 1), ('br', -1, 1)):
        x, z = sx_ * 3.0, sz * 8.0
        m.box(f'leg_{n}', (x - 2, 0, z - 2), (4, 2, 4), plain('#bfe8f4', 0.3))
    saddle(m, 'body', top, -4, 8, 8, leather='#4a6a8a', trim_c='#d8e4f0')
    t0 = m.bone('tail0', 'body', pivot=(0, top - 1, 10), rot=(-40, 0, 0))
    m.box(t0, (-1.5, top - 2, 10), (3, 2, 3), fur(WHITE, 6, 0.5))
    # 갑옷 (갑옷을 입히면 보임): 얼음 판 옆구리·가슴판, 이마 서리 관
    arm = m.bone('armor', 'body', pivot=(0, 17, 0))
    for side in (-1, 1):
        m.box(arm, (side * 4.5 - (1 if side < 0 else 0), 14, -7), (1, 7, 14), trim(plain(ICE, 0.1), '#e8f6ff'))
    m.box(arm, (-4.5, 14, -10.5), (9, 7, 1), trim(plain(ICE, 0.1), '#e8f6ff'))
    ah = m.bone('armor_head', 'head', pivot=(0, 30, -12))
    m.box(ah, (-3.5, 30, -17.5), (7, 1, 1), plain('#e8f6ff', 0.4))
    m.box(ah, (-0.5, 31, -17.5), (1, 2, 1), glow(TEAL, 0.4))
    return m
