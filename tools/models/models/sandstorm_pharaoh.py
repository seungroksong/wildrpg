"""모래무덤의 파라오 (보스, 허스크 뼈대, 크기 1.9). 사암 갑주 + 겹겹이 풀린 붕대, 줄무늬 두건, 금 가면 눈구멍만 청록 발광."""
from kit import plain, plate, cloth, glow, face, stripes, trim, humanoid, Scaled
from vox import Model

SAND = '#d4b06a'
GOLD = '#e2b43c'
BLUE = '#2f5aa8'
WRAP = '#e6dbc0'
TEAL = '#3ff2e0'


def build():
    m0 = Model('sandstorm_pharaoh', 'bosses', seed=15, scale=1 / 1.9)
    m = Scaled(m0, 1.9 / 1.5)  # 보스 크기를 1.5→1.9 로 키움: 픽셀 수를 늘려 도트 크기 유지
    g = humanoid(m, 44, {'head': face(plate(GOLD, 1, rivet=False), [(1, 5, 2, 1, TEAL, True)], mouth=(2, 9, '#8a6a20', 1)),
                         'body': trim(stripes(cloth(WRAP, 2), '#c9b894', 3), GOLD),
                         'arm': stripes(cloth(WRAP, 3), '#c9b894', 2), 'leg': stripes(cloth(WRAP, 4), '#c9b894', 3)}, wide=1.1)
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    # 사암 갑주: 가슴판·허리띠·어깨
    m.box('body', (-bw / 2 - 1, yb + bh - 7, -bd / 2 - 1), (bw + 2, 7, bd + 2), trim(plate(SAND, 5), GOLD))
    m.box('body', (-bw / 2 - 1, yb - 1, -bd / 2 - 1), (bw + 2, 3, bd + 2), plate(GOLD, 6, rivet=False))
    m.box('body', (-3, yb - 10, -bd / 2 - 1.5), (6, 10, 1), stripes(plain(BLUE), GOLD, 2))
    for side in (-1, 1):
        arm = f'arm_{"l" if side > 0 else "r"}'
        m.box(arm, (side * ax - aw / 2 - 1, yb + bh - 5, -aw / 2 - 1), (aw + 2, 5, aw + 2), plate(SAND, 7))
        m.box(arm, (side * ax - aw / 2 - 0.5, yb + 1, -aw / 2 - 0.5), (aw + 1, 2, aw + 1), plain(GOLD, 0.5))
        # 두건 옆 자락 (어깨 앞으로 늘어짐)
        m.box('head', (side * (hs / 2 - 1) - (0 if side > 0 else 3), yb + bh - 8, -hs / 2 + 1), (3, 10, 3), stripes(plain(GOLD), BLUE, 2))
        # 풀린 붕대 자락
        for k in range(2):
            m.box(arm, (side * ax + (k - 1) * 2, yb - 6 - k * 3, aw / 2 - 1), (1, 7 + k * 3, 1), cloth(WRAP, 8 + k, ragged=True))
    # 줄무늬 두건 + 코브라 장식
    m.box('head', (-hs / 2 - 1, top - hs, -hs / 2 + 1), (hs + 2, hs + 1, hs), stripes(plain(GOLD), BLUE, 2))
    m.box('head', (-1, top, -hs / 2 - 0.5), (2, 3, 2), plain(GOLD, 0.6))
    m.box('head', (-1.5, yb + bh - 4, -hs / 2 - 1), (3, 4, 2), stripes(plain(BLUE), GOLD, 2))
    # 갈고리 홀 (오른손)
    st = m.bone('staff', 'arm_r', pivot=(-ax, yb + 2, -4))
    m.box(st, (-ax - 1, 0, -5), (2, 40, 2), stripes(plain(GOLD), BLUE, 3))
    m.box(st, (-ax - 1, 38, -9), (2, 2, 5), plain(GOLD, 0.5))
    m.box(st, (-ax - 1, 34, -10), (2, 5, 2), plain(GOLD, 0.5))
    m.box(st, (-ax - 1.5, 39, -6), (3, 3, 3), glow(TEAL, -0.2))
    # 보스 실루엣: 크게 펼친 두건 자락 + 높은 금관 + 등 뒤 모래 망토
    for side in (-1, 1):
        m.box('head', (side * (hs / 2 + 1) - (0 if side > 0 else 4), yb + bh - 10, -hs / 2 + 1), (4, hs + 9, hs - 1), stripes(plain(GOLD), BLUE, 2))
    m.box('head', (-hs / 2 + 1, top + 1, -hs / 2 + 1), (hs - 2, 4, hs - 2), plate(GOLD, 20, rivet=False))
    m.box('head', (-2, top + 5, -hs / 2 + 2), (4, 5, 4), plate(GOLD, 21, rivet=False))
    m.box('head', (-1, top + 3, -hs / 2 - 1), (2, 2, 1), glow(TEAL))
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    m.box(cape, (-bw / 2 - 3, 1, bd / 2), (bw + 6, yb + bh - 1, 1), cloth('#c8a868', 22, ragged=True))
    return m0
