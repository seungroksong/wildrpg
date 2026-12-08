"""폭풍 그리폰: 매의 얼굴과 깃털, 사자 체형, 청동 마구를 갖춘 비행 탈것."""
from kit import fur, plain, plate, face, saddle, R
from paint import form, pick
from vox import Model

IVORY = '#d7c8ae'
LION = '#ad7548'
BRASS = '#bc8b54'
VERDIGRIS = '#408b85'
QUILL = R('#9282ae')
FLIGHT = ('#574966', '#6c5e83', '#77688c', '#82769b', '#716286')


def feather(color, leading=False):
    ramp = R(color)

    def material(t):
        x, _, z = t.p
        reach = (abs(x) - min(abs(t.cube.x), abs(t.cube.x + t.cube.w))) / t.cube.w
        edge = abs(z - t.cube.z - t.cube.d / 2)
        if leading and t.face == 'top' and edge < 0.65 and reach > 0.87:
            return (171, 224, 247), True
        if edge < 0.6 and t.face == 'top':
            return pick(QUILL, 0.4 - reach), False
        return pick(ramp, form(t, .65, .35, .5) - .9 * reach), False

    return material


def fan(m, parent, side, label, specs, colors, y, lit=False):
    for i, (x, z, length, width, sweep) in enumerate(specs):
        bone = m.bone(f'{label}_{i}', parent, (side * x, y, z), (0, -sweep * side, 0))
        start = x if side > 0 else -x - length
        mat = feather(colors[i % len(colors)], lit and i in (0, 3))
        level = y - i * .12
        m.box(bone, (start, level, z - width / 2), (length, 1, width), mat)
        tip = x + length if side > 0 else -x - length - 2
        m.box(bone, (tip, level, z - (width - 2) / 2), (2, 1, width - 2), mat)


def build():
    m = Model('storm_griffon', 'mounts', seed=40, scale=1.3)
    body = m.bone('body', pivot=(0, 18, 0))
    m.box(body, (-6, 12, -10), (12, 12, 13), fur(IVORY, 1))
    m.box(body, (-5.5, 12.5, 0), (11, 10, 12), fur(LION, 2))
    m.box(body, (-4.5, 14, 10), (9, 8, 5), fur(LION, 3))
    m.box(body, (-6.5, 15, -11), (13, 6, 4), plate('#493840', 4))
    m.box(body, (-6, 15.5, -11.6), (12, 5, 2), plate(BRASS, 5))
    m.box(body, (-5, 16.5, -12.2), (10, 3, 1), plate(VERDIGRIS, 6))
    m.box(body, (-2, 14, -12.3), (4, 6, 1), plate(BRASS, 7))
    m.box(body, (-1, 15.5, -13), (2, 3, 1), plain('#9ed6c4', .4))
    saddle(m, body, 24, -3, 10, 10, leather='#55362f', trim_c=BRASS)

    head = m.bone('head', body, pivot=(0, 22, -10))
    m.box(head, (-4.5, 20, -17), (9, 9, 9), fur('#a49198', 8))
    m.box(head, (-4.5, 25, -21), (9, 6, 10),
          face(fur(IVORY, 9), [(2, 2, 2, 2, '#34273d', False), (2, 3, 1, 1, '#9ce1ef', False)]))
    m.box(head, (-3.5, 30.5, -19.5), (7, 1, 6), fur('#e9dac5', 10))
    m.box(head, (-2, 25.5, -24), (4, 3, 4), plate('#cb8b37', 11, rivet=False))
    m.box(head, (-1.5, 24, -25), (3, 3, 2), plate('#e2a54e', 12, rivet=False))
    m.box(head, (-0.5, 26.5, -25.05), (1, 1, 1), plain('#a4e3f4', .5, glow=True))
    for side, alias in ((-1, 'r'), (1, 'l')):
        x = side * 4.5
        m.cbox(head, x, 26, -19.6, (1, 2, 3), plain('#352a3a'))
        m.cbox(head, side * 5.05, 26.65, -19.9, (1, 1, 1), plain('#aee7ef', .5))
        brow = m.bone(f'brow_{alias}', head, (x, 28, -21), (15, 0, -13 * side))
        m.cbox(brow, x, 28, -17.5, (2, 2, 8), fur(IVORY, 13))
        for i in range(3):
            m.cbox(head, side * (4 + i * .5), 22 - i * 1.2, -16 + i * 2.3, (2, 3, 4),
                   fur(('#b5a3a4', IVORY, '#8e7d95')[i], 14 + i))

        leg = m.bone(f'leg_f{alias}', body, pivot=(x, 14, -7))
        m.cbox(leg, x, 6, -8, (5, 8, 5), fur(IVORY, 18))
        m.cbox(leg, x, 1.5, -8.3, (3, 5, 3), plate('#a77450', 19, rivet=False))
        m.cbox(leg, x, .6, -9.3, (5, 2, 4), plain('#d0985f'))
        for offset in (-1.5, 0, 1.5):
            m.cbox(leg, x + offset, .3, -12, (1, 1, 2), plain('#e8d6b7'))
        leg = m.bone(f'leg_b{alias}', body, pivot=(x, 16, 8))
        m.cbox(leg, x, 5, 8.5, (6, 11, 7), fur(LION, 20))
        m.cbox(leg, x, 1.5, 9, (4, 5, 4), fur('#8c573c', 21))
        m.cbox(leg, x, .4, 6.5, (5, 2, 5), fur(LION, 22))
        for offset in (-1.5, 0, 1.5):
            m.cbox(leg, x + offset, .25, 3.65, (1, 1, 1), plain('#cbb697'))

        wing = m.bone(f'wing_{alias}', body, (7 * side, 23, -6), (10, 0, 34 * side))
        m.cbox(wing, side * 13, 22, -4, (14, 3, 7), fur('#9e8d9c', 25))
        fan(m, wing, side, f'secondary_{alias}',
            [(8, -3, 14, 5, 64), (10, -4, 15, 5, 53), (13, -5, 15, 5, 47),
             (16, -6, 14, 5, 41), (19, -6.5, 12, 5, 34)], FLIGHT, 21.75)
        fan(m, wing, side, f'covert_{alias}',
            [(8, -4, 8, 5, 37), (11, -5, 8, 5, 33), (14, -6, 8, 5, 29),
             (17, -7, 7, 5, 23)], (IVORY, '#b4a0a7', '#cab6ad'), 24.5)

        tip = m.bone(f'wing_{alias}_tip', wing, (22 * side, 23.5, -6), (0, 0, 7 * side))
        fan(m, tip, side, f'primary_{alias}',
            [(20, -8, 19, 4, 2), (20, -6, 18, 5, 12), (20, -4, 17, 5, 23),
             (19, -3, 15, 5, 34), (18, -2, 13, 5, 44)], FLIGHT, 23.25, lit=True)
        fan(m, tip, side, f'upper_{alias}',
            [(21, -8, 9, 4, 7), (21, -6, 8, 4, 18), (21, -4, 7, 4, 30)],
            (IVORY, '#b1a1b7', '#9586a9'), 24.3)

    tail = m.bone('tail0', body, (0, 17, 13), (18, 0, 0))
    m.cbox(tail, 0, 16, 17, (2, 2, 8), fur(LION, 31))
    tip = m.bone('tail1', tail, (0, 17, 21), (-40, 0, 0))
    m.cbox(tip, 0, 16, 24, (2, 2, 6), fur(LION, 32))
    m.cbox(tip, 0, 15, 27, (4, 3, 5), fur('#746278', 33))
    m.cbox(tip, 0, 16, 30, (2, 2, 3), fur('#99869c', 34))
    return m
