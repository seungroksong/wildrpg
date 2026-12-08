"""흑철 늑대 (탈것). 심층암·흑철 판금 안장과 어깨 보호대, 두 눈과 목걸이 룬만 청백색 발광."""
from kit import fur, plate, glow, face, plain, quad, saddle, trim
from vox import Model

FUR = '#3e3f48'
IRON = '#2e3036'
RUNE = '#bfeaff'


def build():
    m = Model('dire_wolf', 'mounts', seed=31)
    g = quad(m, {'body': fur(FUR, 1), 'leg': fur(FUR, 2, -0.3), 'head': face(fur(FUR, 3), [(1, 2, 2, 1, RUNE, True)]),
                 'neck': fur(FUR, 4, 0.2)}, bw=11, bh=9, bl=24, lh=12, lw=4, head=(9, 8, 8), head_y=22, head_z=-11, neck=(9, 6))
    top = g['top']
    # 갈기 털뭉치 (어깨 위로 부풂)
    m.box('body', (-6.5, top - 3, -12), (13, 5, 9), fur(FUR, 5, 0.5))
    # 주둥이 + 이빨, 귀
    m.box('head', (-3, 17, -25), (6, 4, 6), fur(FUR, 6, 0.3))
    m.box('head', (-2.5, 16, -24.5), (1, 1, 1), plain('#e8e2d0', 0.5))
    m.box('head', (1.5, 16, -24.5), (1, 1, 1), plain('#e8e2d0', 0.5))
    m.box('head', (-2, 21, -25.5), (4, 1, 1), plain('#1a1a1e'))
    for x in (-4.5, 2.5):
        m.box('head', (x, 26, -15), (2, 4, 2), fur(FUR, 7))
    # 흑철 안장·어깨 보호대·목걸이 룬
    saddle(m, 'body', top, -4, 10, 9, leather='#2a2a30', trim_c='#6a6e78')
    for side in (-1, 1):
        m.box('body', (side * 5.5 - (1 if side < 0 else 0) - 0.5 * side, top - 6, -12), (2, 6, 7), plate(IRON, 8 + side))
    m.box('head', (-5, 17, -12), (10, 2, 3), plate(IRON, 10, rivet=False))
    m.box('head', (-1, 16, -13), (2, 2, 1), glow(RUNE))
    # 등줄기 흑철 가시 판 (어깨→엉덩이, 점점 작게)
    for i, (z, h) in enumerate(((-6, 4), (-1, 3), (4, 3), (8, 2))):
        m.box('body', (-0.5, top, z), (1, h, 3), plate(IRON, 20 + i, rivet=False))
    # 어깨 가시 (보호대 위로 뒤로 젖혀진 뿔)
    for side in (-1, 1):
        m.box('body', (side * 6 - 0.5, top - 1, -10), (1, 4, 1), plain('#c8ccd4', 0.5))
    # 갑옷 (갑옷을 입히면 보임): 옆 판금 + 룬 띠, 가슴판, 투구 + 앞으로 뻗은 뿔
    arm = m.bone('armor', 'body', pivot=(0, 16, 0))
    for side in (-1, 1):
        x = side * 5.5 - (1 if side < 0 else 0)
        m.box(arm, (x, 13, -9), (1, 7, 16), trim(plate(IRON, 30 + side), '#6a6e78'))
        m.box(arm, (x + 0.1 * side, 16, -7), (1, 1, 12), glow(RUNE, -0.3))
    m.box(arm, (-5, 13, -13), (10, 7, 1), plate(IRON, 33))
    m.box(arm, (-1, 15, -13.5), (2, 3, 1), glow(RUNE))
    ah = m.bone('armor_head', 'head', pivot=(0, 26, -15))
    m.box(ah, (-5, 26, -19.5), (10, 1, 9), plate(IRON, 34))
    m.box(ah, (-3.5, 22, -25.5), (7, 1, 7), plate(IRON, 35, rivet=False))
    for x in (-4, 3):
        m.box(ah, (x, 27, -17), (1, 2, 1), plain('#c8ccd4', 0.4))
        m.box(ah, (x, 28, -19), (1, 1, 2), plain('#e8eaf0', 0.6))
    # 꼬리
    t0 = m.bone('tail0', 'body', pivot=(0, top - 2, 12), rot=(-35, 0, 0))
    m.box(t0, (-2, top - 4, 12), (4, 4, 6), fur(FUR, 11, 0.3))
    t1 = m.bone('tail1', t0, pivot=(0, top - 2, 18), rot=(20, 0, 0))
    m.box(t1, (-2.5, top - 4.5, 18), (5, 5, 6), fur(FUR, 12, 0.5))
    return m
