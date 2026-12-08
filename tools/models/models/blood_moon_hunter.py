"""핏빛 달의 사냥꾼 (보스, 변명자 뼈대, 크기 1.8). 긴 붉은 코트, 챙 넓은 모자, 붉은 눈, 오른손 낫과 왼손 사냥총."""
from kit import plain, cloth, plate, glow, face, wood, humanoid, trim, Scaled
from vox import Model

COAT = '#7a2630'
SKIN = '#9a8a82'
HAT = '#2c2228'
BLOOD = '#ff5a5a'
STEEL = '#8a8e96'


def build():
    m0 = Model('blood_moon_hunter', 'bosses', seed=20, scale=1 / 1.8)
    m = Scaled(m0, 1.8 / 1.2)  # 보스 크기를 1.2→1.8 로 키움: 픽셀 수를 늘려 도트 크기 유지
    g = humanoid(m, 37, {'head': face(plain(SKIN), [(1, 5, 2, 1, BLOOD, True)]),
                         'body': trim(cloth(COAT, 1), '#c9a24a', top=False), 'arm': cloth(COAT, 2), 'leg': plain('#2a2430')})
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    # 무릎까지 오는 코트 자락 + 깃
    m.box('body', (-bw / 2 - 1, yb - 8, -bd / 2 - 1), (bw + 2, 9, bd + 2), cloth(COAT, 3, ragged=True, lv=-0.2))
    m.box('body', (-bw / 2 - 1, yb + bh - 2, -bd / 2 - 1), (bw + 2, 4, bd + 2), cloth('#5a1c24', 4))
    m.box('head', (-hs / 2, yb + bh, -hs / 2), (hs, 3, hs + 0.5), cloth('#3a2a2e', 5))  # 복면
    # 모자
    m.box('head', (-hs / 2 - 4, top, -hs / 2 - 4), (hs + 8, 1, hs + 8), plain(HAT, -0.2))
    m.box('head', (-hs / 2, top + 1, -hs / 2), (hs, 4, hs), trim(plain(HAT), COAT, top=False))
    # 낫
    sc = m.bone('scythe', 'arm_r', pivot=(-ax, yb + bh - 13, 0), rot=(-30, 0, 0))
    m.box(sc, (-ax - 0.5, yb + bh - 18, -1), (1, 24, 1), wood('#3a2a20', 6))
    m.box(sc, (-ax - 1, yb + bh + 4, -12), (2, 3, 12), plate(STEEL, 7, rivet=False))
    m.box(sc, (-ax - 0.5, yb + bh + 2, -12), (1, 2, 3), glow(BLOOD, -0.3))
    # 사냥총
    gun = m.bone('gun', 'arm_l', pivot=(ax, yb + bh - 13, 0), rot=(-70, 0, 0))
    m.box(gun, (ax - 1, yb + bh - 22, -1), (2, 10, 2), plate('#3a3a40', 8, rivet=False))
    m.box(gun, (ax - 1.5, yb + bh - 15, -1.5), (3, 4, 3), wood('#5a3d26', 9))
    # 보스 실루엣: 땅까지 끌리는 찢어진 코트 자락 + 큰 낫날
    cape = m.bone('cape', 'body', pivot=(0, yb + bh - 2, bd / 2))
    m.box(cape, (-bw / 2 - 2, 0, bd / 2 + 0.5), (bw + 4, yb + bh - 2, 1), cloth(COAT, 20, ragged=True, lv=-0.3))
    m.box(sc, (-ax - 1, yb + bh + 1, -20), (2, 3, 9), plate(STEEL, 21, rivet=False))
    m.box(sc, (-ax - 1, yb + bh - 3, -22), (2, 5, 3), plate(STEEL, 22, rivet=False))
    return m0
