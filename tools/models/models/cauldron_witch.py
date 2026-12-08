"""진흙늪의 가마솥 마녀 (보스, 마녀 뼈대, 크기 1.8). 등에 끓는 가마솥을 맨 굽은 실루엣, 맹그로브 지팡이, 솥의 독거품만 발광."""
from kit import plain, plate, cloth, glow, face, wood, humanoid, Scaled
from vox import Model

SKIN = '#86a05e'
ROBE = '#4d5a36'
HAT = '#352a48'
BREW = '#a6ff3d'
IRON = '#2e2e33'


def build():
    m0 = Model('cauldron_witch', 'bosses', seed=14, scale=1 / 1.8)
    m = Scaled(m0, 1.8 / 1.4)  # 보스 크기를 1.4→1.8 로 키움: 픽셀 수를 늘려 도트 크기 유지
    g = humanoid(m, 34, {'head': face(plain(SKIN), [(1, 4, 2, 1, '#f2e25a', True)], mouth=(3, 7, '#3a2a22', 1)),
                         'body': cloth(ROBE, 1), 'arm': cloth(ROBE, 2), 'leg': cloth('#3b3328', 3)}, wide=1.1)
    m.by['body'].rot = (-14, 0, 0)
    m.by['head'].rot = (10, 0, 0)
    yb, bw, bh, bd, hs, top, ax = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax']
    # 치마처럼 늘어진 누더기 옷
    m.box('body', (-bw / 2 - 1, 2, -bd / 2 - 1), (bw + 2, yb - 2, bd + 2), cloth(ROBE, 4, ragged=True))
    # 코·사마귀
    m.box('head', (-1, top - 6, -hs / 2 - 3), (2, 3, 3), plain(SKIN, -0.3))
    m.box('head', (0, top - 5, -hs / 2 - 4), (1, 1, 1), plain('#5e7a3e'))
    # 마녀 모자: 넓은 챙 + 단 + 꺾인 끝
    m.box('head', (-hs / 2 - 5, top - 1, -hs / 2 - 5), (hs + 10, 2, hs + 10), cloth(HAT, 5))
    m.box('head', (-hs / 2, top + 1, -hs / 2), (hs, 5, hs), cloth(HAT, 6))
    m.box('head', (-hs / 2 + 1, top + 1, -hs / 2 - 0.1), (hs - 2, 1, 1), plain('#7d4fa8'))
    m.box('head', (-hs / 2 + 2, top + 6, -hs / 2 + 2), (hs - 4, 4, hs - 4), cloth(HAT, 7))
    tip = m.bone('hat_tip', 'head', pivot=(0, top + 10, 0), rot=(-35, 0, 10))
    m.box(tip, (-1.5, top + 10, -1.5), (3, 5, 3), cloth(HAT, 8))
    # 등의 가마솥 (끓는 독)
    pot = m.bone('cauldron', 'body', pivot=(0, yb + 4, bd / 2))
    z0 = bd / 2 + 1
    m.box(pot, (-7, yb - 2, z0), (14, 11, 13), plate(IRON, 9))
    m.box(pot, (-8, yb + 8, z0 - 1), (16, 2, 15), plate(IRON, 10, rivet=False))
    m.box(pot, (-6, yb + 9, z0 + 1), (12, 1, 11), glow(BREW))
    for x, z, h in ((-3, 4, 2), (2, 7, 3), (-1, 10, 1)):
        m.box(pot, (x, yb + 10, z0 + z - 2), (2, h, 2), glow(BREW, 0.2))
    for side in (-1, 1):
        m.box(pot, (side * 4 - 0.5, yb + 4, z0 - 1), (1, 8, 1), plain('#5a3d26'))
    # 맹그로브 지팡이 (왼손)
    st = m.bone('staff', 'arm_l', pivot=(ax, yb + 2, -4), rot=(0, 0, -6))
    m.box(st, (ax - 1, 0, -5), (2, 36, 2), wood('#6b3f2a', 11))
    m.box(st, (ax - 2, 34, -6), (4, 4, 4), wood('#5a3322', 12))
    m.box(st, (ax + 1, 37, -5), (3, 2, 2), wood('#5a3322', 13))
    # 보스 실루엣: 솥에 꽂힌 큰 국자 + 솥 둘레 해골 장식
    m.box(pot, (3, yb + 9, z0 + 4), (2, 14, 2), wood('#6b3f2a', 20))
    m.box(pot, (2, yb + 22, z0 + 3), (4, 2, 4), plate(IRON, 21, rivet=False))
    for x in (-6, 4):
        m.box(pot, (x, yb + 2, z0 + 13), (3, 3, 1), plain('#e0d6c0', 0.4))
    return m0
