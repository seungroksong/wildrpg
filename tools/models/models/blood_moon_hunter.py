"""붉은 달의 밤사냥꾼: 가죽과 암적색 외투, 초승달 곡검."""
from kit import Scaled, cloth, face, glow, humanoid, plain, plate, trim, wood
from vox import Model

COAT = '#702936'
LEATHER = '#362a34'
HAT = '#332b3a'
EDGE = '#b76668'
STEEL = '#6d626e'


def build():
    result = Model('blood_moon_hunter', 'bosses', seed=20, scale=1 / 1.8)
    m = Scaled(result, 1.8 / 1.2)
    g = humanoid(m, 37, {
        'head': face(plain('#77727a'), [(1, 5, 2, 1, '#f77870', True)]),
        'body': cloth(COAT, 1), 'arm': cloth(COAT, 2), 'leg': plain('#322b36'),
    })
    yb, bw, bh, bd, hs, top, ax, aw = (g[key] for key in ('yb', 'bw', 'bh', 'bd', 'hs', 'top', 'ax', 'aw'))
    m.box('head', (-hs / 2 - .35, top - hs, -hs / 2 - .5), (hs + .7, 3, hs), cloth('#45353f', 3))
    hat = m.bone('hunter_hat', 'head', (0, top, 0), (8, 0, -9))
    m.box(hat, (-hs / 2 - 3, top -.8, -hs / 2 - 4), (hs + 6, 1, hs + 7), plate(HAT, 4, rivet=False))
    m.box(hat, (-hs / 2 - 4.8, top -.25, -hs / 2 - 2.5), (hs + 10, 1, hs + 4), plain(HAT))
    m.box(hat, (-hs / 2, top + .7, -hs / 2), (hs, 4, hs), trim(cloth(HAT, 5), '#915052', top=False))
    m.box(hat, (-3, top + 4.5, -3), (6, 1, 6), plain('#443746'))
    m.box(hat, (1.5, top + .8, -hs / 2 -.65), (2, 1, 1), plate('#b17e67', 6, rivet=False))

    m.box('body', (-bw / 2 + .5, yb + 1, -bd / 2 -.7), (bw - 1, bh - 1, 1), plain(LEATHER))
    for i, side in enumerate((-1, 1)):
        x = side * 3
        lapel = m.bone(f'lapel_{i}', 'body', (x, yb + bh, -bd / 2 - 1), (0, 0, side * -15))
        m.box(lapel, (x - 1, yb + 5, -bd / 2 - 1.3), (2, bh - 4, 1), trim(cloth('#883d48', 7 + i), EDGE))
        arm = 'arm_r' if side < 0 else 'arm_l'
        m.box(arm, (side * ax - aw / 2 -.4, yb + bh - 5, -aw / 2 -.45), (aw + 1, 3, aw + 1), plate(LEATHER, 9 + i))
        m.box(arm, (side * ax - aw / 2 - .4, yb + 1.2, -aw / 2 -.4), (aw + 1, 3, aw + 1),
              trim(cloth(LEATHER, 11 + i), '#77424b'))
    for y in (yb + 3, yb + 6, yb + 9):
        m.box('body', (.55, y, -bd / 2 - 1.2), (1, 1, 1), plate('#ae7761', 13, rivet=False))

    cape = m.bone('cape', 'body', (0, yb + bh - 3, bd / 2))
    for i, (x, y, width, tilt) in enumerate(((-4.6, 2, 4, -9), (-1.6, 4, 3, -3), (1.25, 1, 4, 4), (4.55, 3, 3, 11))):
        hem = m.bone(f'coat_tail_{i}', cape, (x, yb + 1, bd / 2), (5 + i * 2, 0, tilt))
        m.box(hem, (x - width / 2, y, bd / 2 + .3 + .24 * i), (width, yb + bh - 3 - y, 1),
              trim(cloth(COAT if i % 2 else '#552936', 18 + i, ragged=True), '#91505a', top=False))

    hand = yb + 1
    sc = m.bone('scythe', 'arm_r', (-ax, hand, -2.8), (-12, 0, -13))
    m.box(sc, (-ax - .5, hand - 7, -3.4), (1, 23, 1), wood('#4b3437', 24))
    m.box(sc, (-ax - 1, hand + 13.9, -3.95), (2, 3, 2), plate('#7c525a', 25, rivet=False))
    # 위쪽은 낫등, 아래쪽으로 내려가는 잘린 조각은 곡선 날과 붉게 달군 날끝.
    for i, (dx, dy, width, height) in enumerate(((1, 15, 5, 2), (5, 14, 5, 2),
                                                  (9, 13, 4, 2), (12, 11, 4, 3),
                                                  (14, 8, 3, 4), (15.5, 5, 2, 4), (16, 3, 1, 3))):
        x = -ax - dx - width + 2
        m.box(sc, (x, hand + dy, -3.7 + i * .055), (width, height, 1), plate(STEEL, 26 + i, rivet=False))
        m.box(sc, (x, hand + dy -.55, -4 + i * .055), (width, 1, 1), plain(EDGE, .1))
    m.box(sc, (-ax - 15.65, hand + 3.15, -4.12), (1, 2, 1), glow('#f38277', -.2))

    offhand = m.bone('gun', 'arm_l', (ax, hand, -1), (-55, 0, -9))
    m.box(offhand, (ax - 1, hand - 5, -1.8), (2, 4, 2), wood('#553b36', 36))
    m.box(offhand, (ax - 1, hand - 2, -2), (2, 10, 2), plate('#46404b', 37, rivet=False))
    m.box(offhand, (ax - 1.3, hand + 5.2, -2.15), (3, 1, 2), plate('#837172', 38, rivet=False))
    return result
