"""진흙늪의 가마솥 마녀: 맹그로브 지팡이와 한쪽 어깨에 기운 양조 가마솥."""
from kit import Scaled, bone, cloth, face, glow, humanoid, plain, plate, trim, wood
from vox import Model

SKIN = '#87915a'
ROBE = '#48553a'
HAT = '#343045'
IRON = '#43464a'
COPPER = '#8c6449'
BREW = '#bded55'


def build():
    result = Model('cauldron_witch', 'bosses', seed=14, scale=1 / 1.8)
    m = Scaled(result, 1.8 / 1.4)
    g = humanoid(m, 34, {
        'head': face(plain(SKIN), [(1, 4, 2, 1, '#d5ce74', False)]),
        'body': cloth(ROBE, 1), 'arm': cloth(ROBE, 2), 'leg': cloth('#3b3328', 3),
    }, wide=1.1)
    m.by['body'].rot = (-12, 0, -5)
    m.by['head'].rot = (9, 0, 5)
    yb, bw, bh, bd, hs, top, ax = (g[key] for key in ('yb', 'bw', 'bh', 'bd', 'hs', 'top', 'ax'))
    m.box('body', (-bw / 2 - 1, 3, -bd / 2 - 1), (bw + 2, yb - 2, bd + 2), cloth('#363531', 4, ragged=True))
    for side in (-1, 1):
        x = side * 3
        panel = m.bone(f'robe_panel_{side}', 'body', (x, yb + 1, -bd / 2), (5, 0, side * -8))
        m.box(panel, (x - 1.5, 2 + (side > 0) * 2, -bd / 2 - 1.35), (3, yb, 1),
              trim(cloth(ROBE, 6 + side, ragged=True), '#837158', top=False))
        m.box('head', (x - 1, top - 7.2, -hs / 2 - .4), (2, 2, 1), plain('#626449'))
    m.box('body', (-bw / 2 - .4, yb, -bd / 2 - .6), (bw + 1, 2, 1), plate('#594135', 8, rivet=False))
    m.box('body', (1, yb - .2, -bd / 2 - 1.05), (2, 2, 1), plate(COPPER, 9, rivet=False))
    m.box('head', (-1, top - 6, -hs / 2 - 3), (2, 2, 3), plain(SKIN, -.2))
    m.box('head', (-.5, top - 7, -hs / 2 - 3.1), (1, 2, 1), plain('#667247'))
    m.box('head', (-1, top - 7.55, -hs / 2 - .28), (3, 1, 1), plain('#46392e'))

    hat = m.bone('crooked_hat', 'head', (0, top, 0), (8, -9, -11))
    m.box(hat, (-8.5, top - 1, -6), (17, 1, 13), cloth(HAT, 10))
    m.box(hat, (-7, top - .1, -7), (14, 1, 14), cloth(HAT, 11))
    m.box(hat, (-4.5, top, -4), (9, 4, 8), trim(cloth(HAT, 12), '#61455b', top=False))
    m.box(hat, (-1.9, top + .3, -4.52), (2, 2, 1), plate(COPPER, 13, rivet=False))
    tip = m.bone('hat_tip', hat, (0, top + 4, 0), (-16, 0, -23))
    m.box(tip, (-3.5, top + 3.65, -3), (7, 4, 6), cloth(HAT, 14))
    m.box(tip, (-2, top + 7.35, -1.5), (4, 3, 4), cloth(HAT, 15))
    m.box(tip, (.1, top + 10.1, -.6), (2, 3, 2), cloth(HAT, 16))

    pot = m.bone('cauldron', 'body', (-4.5, yb + 6, 6), (-22, 0, 17))
    cy = yb + 9
    m.box(pot, (-10, cy - 6, 4), (12, 6, 11), plate(IRON, 21))
    m.box(pot, (-11, cy - 3, 3), (14, 4, 13), plate('#565458', 22))
    m.box(pot, (-9, cy - 7, 5), (10, 2, 9), plate('#32343d', 23))
    for z in (2.9, 15):
        m.box(pot, (-11.4, cy + 1, z), (15, 2, 1), plate(COPPER, 24, rivet=False))
    for x in (-11.4, 2.6):
        m.box(pot, (x, cy + 1, 3.9), (1, 2, 11), plate(COPPER, 25, rivet=False))
    m.box(pot, (-10.2, cy + 1.05, 4.15), (13, 1, 11), plain('#719c42', .25))
    for x, z, dy, size in ((-9, 7, 1.8, 2), (-5, 10, 3.5, 1), (-2, 6, 2.25, 2), (-7.5, 13, 4.8, 1)):
        m.box(pot, (x, cy + dy, z), (size, 1, size), glow(BREW, .3))
    for x in (-7.5, -1.5):
        m.box(pot, (x, cy - 4.15, .8), (1, 13, 2), plain('#72513b'))
    m.box(pot, (-6.1, cy - 2.85, 15.8), (4, 3, 1),
          face(bone('#b9a887', 26), [(.15, 1, 1, 1, '#342b2e', False)]))
    ladle = m.bone('ladle', pot, (-4, cy + 1, 12), (19, 0, -19))
    m.box(ladle, (-4.5, cy + 1, 11), (1, 11, 1), wood('#694330', 27))
    m.box(ladle, (-5.5, cy + 10.7, 9.8), (3, 2, 3), plate('#514950', 28, rivet=False))

    st = m.bone('staff', 'arm_l', (ax, yb + 2, -3), (5, 0, 7))
    m.box(st, (ax - 1, 0, -4), (2, 30, 2), wood('#684a36', 31))
    bend = m.bone('staff_bend', st, (ax, 29, -3), (0, 0, -15))
    m.box(bend, (ax - 1, 27.5, -4), (2, 9, 2), wood('#775a3b', 32))
    m.box(bend, (ax - 1, 36, -4), (5, 2, 2), wood('#775a3b', 33))
    m.box(bend, (ax + 2.85, 33, -4), (2, 4, 2), wood('#604733', 34))
    m.box(bend, (ax + 1, 32.1, -4), (3, 1, 2), wood('#604733', 35))
    m.box(st, (ax - 1.15, 13, -4.15), (2, 3, 2), trim(plain('#453c35'), '#987855'))
    return result
