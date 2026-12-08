"""폐광의 등불 망령: 녹슨 광부 장비와 해진 영혼 천, 열린 철제 랜턴."""
from kit import bone, cloth, face, glow, humanoid, plain, plate, trim, wood
from vox import Model

CLOAK = '#30495d'
IRON = '#424757'
RUST = '#75503c'
SOUL = '#8de9ef'


def build():
    m = Model('lantern_wraith', 'bosses', seed=17, scale=1 / 3)
    g = humanoid(m, 30, {
        'head': face(bone('#b8c6bd', 1), [(.6, 4, 2, 2, '#2b4456', False)]),
        'body': cloth(CLOAK, 2), 'arm': cloth('#3a596b', 3), 'leg': None,
    }, wide=1.1, legs=False, y0=10)
    yb, bw, bh, bd, hs, top, ax = (g[key] for key in ('yb', 'bw', 'bh', 'bd', 'hs', 'top', 'ax'))
    m.box('head', (-2, top - 8.3, -hs / 2 - .4), (4, 2, 2), bone('#9eaead', 4))
    for x in (-1.8, .8):
        m.box('head', (x, top - 5.3, -hs / 2 - .18), (1, 1, 1), glow(SOUL, -.1))
    m.box('head', (-hs / 2 - 1, top - 2.5, -hs / 2 - 1), (hs + 2, 3, hs + 2), plate(RUST, 5))
    m.box('head', (-hs / 2, top + .25, -hs / 2), (hs, 2, hs), plate(IRON, 6))
    m.box('head', (-hs / 2 + 1, top + 2, -hs / 2 + 1), (hs - 2, 1, hs - 2), plate('#717678', 7))
    m.box('head', (-hs / 2 - 1, top - 2.5, -hs / 2 - 3), (hs + 2, 1, 3), plate(IRON, 8, rivet=False))
    m.box('head', (-1.5, top - 1.75, -hs / 2 - 2.35), (3, 3, 2), plate(RUST, 9))
    m.box('head', (-.5, top -.75, -hs / 2 - 2.8), (1, 1, 1), glow('#c5ebd9', .2))
    m.box('body', (-bw / 2 - 1, yb + bh - 2.2, -bd / 2 - 1), (bw + 2, 3, bd + 2),
          trim(cloth('#4b6577', 10), '#657784', bottom=False))

    cape = m.bone('cape', 'body', (0, yb + bh - 2, bd / 2 + .6))
    m.box(cape, (-bw / 2 - 1, yb - 5.1, bd / 2 + .4), (bw + 2, bh + 4, 2), cloth(CLOAK, 11))
    strips = [(-6.1, 5.8, 2, -12), (-3.6, 2.8, 3, -7), (-.4, 6.5, 2, 3),
              (2.3, 1.7, 3, 8), (5.6, 8.1, 2, 14)]
    for i, (x, y, w, tilt) in enumerate(strips):
        z = 3.9 + i * .15
        tatters = m.bone(f'shroud_{i}', cape, (x, 21, z), (6 + i * 2, 0, tilt))
        m.box(tatters, (x - w / 2, y + 3, z), (w, round(22 - y), 2),
              cloth(('#35566a', '#456b80', '#385f71')[i % 3], 14 + i, ragged=True))
        m.box(tatters, (x - (w - 1) / 2, y, z + .25), (w - 1, 4, 1),
              trim(cloth('#528792', 19 + i, ragged=True), '#85b9bc', top=False))
    for i, (x, y, z, lean) in enumerate(((-4.2, 8, -2.5, -8), (-.8, 4, -3, 4), (2.7, 6, -2.7, 10))):
        tail = m.bone(f'front_tatter_{i}', 'body', (x, yb + 2, z), (-7, 0, lean))
        m.box(tail, (x - 1.5, y + 2, z), (3, yb - y + 1, 2), cloth('#36596d', 24 + i, ragged=True))
        m.box(tail, (x - 1, y, z + .35), (2, 3, 1), cloth('#61949d', 28 + i, ragged=True))

    hand = yb + bh - 11
    lan = m.bone('lantern', 'arm_l', (ax, hand, -2))
    m.box(lan, (ax - 1.5, hand - 2, -2.6), (3, 1, 1), plate(RUST, 32))
    for side in (-1, 1):
        m.box(lan, (ax + side - .5, hand - 4, -2.6), (1, 2, 1), plate(IRON, 33))
    m.box(lan, (ax - 3, hand - 5, -4), (6, 1, 5), plate(IRON, 34))
    m.box(lan, (ax - 3, hand - 12, -4), (6, 1, 5), plate(IRON, 35))
    for x in (-2.5, 1.5):
        for z in (-3.7, -.1):
            m.box(lan, (ax + x, hand - 11.1, z), (1, 6, 1), plate(RUST, 36, rivet=False))
    m.box(lan, (ax - 1, hand - 10.8, -3), (2, 4, 3), glow('#55c7cf', .1))
    m.box(lan, (ax - .5, hand - 7.1, -2.3), (1, 2, 1), glow(SOUL, .2))

    pk = m.bone('pickaxe', 'arm_r', (-ax, hand, -2), (-27, 0, 0))
    m.box(pk, (-ax - .5, hand - 5, -2.8), (1, 18, 1), wood('#5d4739', 40))
    m.box(pk, (-ax - 1, hand + 11.8, -7), (2, 2, 10), plate(IRON, 41, rivet=False))
    m.box(pk, (-ax - .5, hand + 10.5, -11), (1, 2, 5), plate('#727780', 42, rivet=False))
    m.box(pk, (-ax - .5, hand + 10.5, 2), (1, 2, 3), plate(RUST, 43, rivet=False))
    return m
