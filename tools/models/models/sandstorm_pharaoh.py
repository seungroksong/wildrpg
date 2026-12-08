"""모래무덤의 파라오 (보스, 허스크 뼈대, 크기 1.9). 사암 갑주 + 겹겹이 풀린 붕대, 줄무늬 두건, 금 가면 눈구멍만 청록 발광."""
from kit import plain, plate, cloth, stripes, trim, humanoid, R, Scaled
from vox import Model
from paint import pick, form

SAND = '#d4b06a'
GOLD = '#e2b43c'
BLUE = '#2f5aa8'
WRAP = '#e6dbc0'
TEAL = '#3ff2e0'


def funeral_mask():
    brass = R(GOLD)
    shade = R('#826345')

    def paint(t):
        x, y = t.fx, t.fy
        if t.face == 'front':
            if y in (4, 5) and (1 <= x <= 4 or t.fw - 5 <= x <= t.fw - 2):
                return ((92, 239, 214), True) if y == 5 and x in (3, t.fw - 4) else ((48, 62, 58), False)
            if (x, y) in ((3, 6), (3, 7), (2, 8), (2, 9), (3, 10), (4, 11)):
                return pick(shade, -1.3), False
            if y == 10 and abs(x - t.fw / 2) < 2.4:
                return pick(shade, -.6), False
        return pick(brass, form(t, .9, .55, .6)), False

    return paint


def build():
    m0 = Model('sandstorm_pharaoh', 'bosses', seed=15, scale=1 / 1.9)
    m = Scaled(m0, 1.9 / 1.5)  # 보스 크기를 1.5→1.9 로 키움: 픽셀 수를 늘려 도트 크기 유지
    g = humanoid(m, 44, {'head': funeral_mask(),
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
        x = side * (hs / 2 + 1.3)
        hood = m.bone(f'nemes_{side}', 'head', (x, top - 2, -2), (1, 0, side * 13))
        striped = stripes(plate('#c39a57', 9, rivet=False), '#4f6f81', 3)
        m.box(hood, (x - 2, top - hs - 5, -hs / 2 + .65), (4, hs + 5, hs - 1), striped)
        m.box(hood, (x - 2.6, top - hs - 7, -hs / 2 + 1), (5, 3, 3), plate('#96724d', 10))
        sleeve = m.bone(f'wrap_{side}', arm, (side * ax, yb + 2, aw / 2), (8, 0, -13 * side))
        m.box(sleeve, (side * ax - 1, yb - 8, aw / 2 - .6), (2, 12, 1), cloth(WRAP, 12, ragged=True))
        m.box(sleeve, (side * ax + .2, yb - 5, aw / 2 + .5), (1, 9, 1), cloth('#ad9d87', 13, ragged=True))
    m.box('head', (-hs / 2 - 1, top - 1.25, -hs / 2 - .4), (hs + 2, 3, hs + 1),
          trim(plate('#ac8350', 14, rivet=False), GOLD))
    m.box('head', (-1.05, top - 3.8, -hs / 2 -.8), (2, 4, 1), plate('#d1aa60', 15, rivet=False))
    crest = m.bone('cobra_crest', 'head', (0, top, -hs / 2), (-15, 0, 0))
    m.box(crest, (-1.05, top, -hs / 2 - .4), (2, 8, 2), plate(GOLD, 16, rivet=False))
    m.box(crest, (-2.5, top + 3, -hs / 2 - .6), (5, 3, 2), plate('#a7804e', 17, rivet=False))
    m.box(crest, (-1.4, top + 7, -hs / 2 - 1.45), (3, 2, 3), plate('#c4a15a', 18, rivet=False))
    # 갈고리 홀 (오른손)
    st = m.bone('staff', 'arm_r', pivot=(-ax, yb + 2, -4))
    m.box(st, (-ax - 1, 0, -5), (2, 40, 2), stripes(plain(GOLD), BLUE, 3))
    m.box(st, (-ax - 1, 38, -9), (2, 2, 5), plain(GOLD, 0.5))
    m.box(st, (-ax - 1, 34, -10), (2, 5, 2), plain(GOLD, 0.5))
    m.box(st, (-ax - 1.5, 39, -6), (3, 3, 3), plain('#67a99e', .4))
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    for k, (x, y, w, spread) in enumerate(((-5, 5, 5, -12), (0, 3, 6, 2), (5, 7, 4, 13))):
        cloth_panel = m.bone(f'dune_panel_{k}', cape, (x, yb + bh - 1, bd / 2), (5 + k * 5, 0, spread))
        m.box(cloth_panel, (x - w / 2, y, bd / 2 + k * .35), (w, yb + bh - y, 1),
              trim(cloth('#a98552', 22 + k, ragged=True), '#d0ac6c', top=False))
    return m0
