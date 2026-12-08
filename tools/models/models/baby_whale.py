"""아기 고래: 짧고 둥근 체형, 크림색 목주름과 위로 벌어진 꼬리지느러미."""
from kit import plain, R
from paint import form, pick, tex_jitter
from vox import Model

BLUE = R('#75b4d9')
INDIGO = R('#6f80ba')
CREAM = R('#e8d5b7')
LILAC = R('#a491cf')


def skin(t):
    x, y, z = t.p
    if t.face in ('east', 'west', 'front'):
        eye_z = z + 3.6
        eye_x = abs(x) - 3.2
        side_eye = t.face in ('east', 'west') and 5.4 <= y < 7.8 and -1.15 < eye_z < .95
        front_eye = t.face == 'front' and z < -6.7 and 5.4 <= y < 7.2 and -.7 < eye_x < .6
        if side_eye or front_eye:
            if y > 6.8 and (eye_z < -.2 or front_eye):
                return (240, 251, 255), False
            return (39, 42, 77) if y > 6.05 else (81, 103, 158), False
        if 4.8 <= y < 5.8 and t.face in ('east', 'west') and -4.25 < z < -2.25:
            return (217, 152, 179), False
        if 4.2 <= y < 5.25 and z < -6.65 and abs(x) < 1.1:
            return (113, 105, 142), False

    shade = form(t, .55, .6, .35) + tex_jitter(t, 3, .15)
    if y < 4.4 or t.face == 'bottom':
        groove = z < 2 and int(abs(z + 7)) % 3 == 2
        return pick(CREAM, shade - (.8 if groove else 0)), False
    if t.face in ('east', 'west') and y < 6.1 and int(abs(x) + z) % 5 == 0:
        return pick(LILAC, shade + .3), False
    return pick(BLUE if y > 6.5 or z < -3.5 else INDIGO, shade + (y - 6.5) * .35), False


def flipper(t):
    _, y, z = t.p
    return pick(BLUE if z < 0 else LILAC, form(t, .8, .55, .4) + y * .12 - .5), False


def build():
    m = Model('baby_whale', 'pets', seed=46)
    body = m.bone('body', pivot=(0, 5, 0))
    m.cbox(body, 0, 2, -1.25, (10, 6, 11), skin)
    m.cbox(body, 0, 7.75, -1.5, (8, 2, 10), skin)
    m.cbox(body, 0, 9.6, -1.75, (6, 1, 8), skin)
    m.cbox(body, 0, 3.5, -6.2, (8, 4, 3), skin)
    m.cbox(body, 0, 1, -2, (8, 2, 9), skin)
    m.cbox(body, 0, 1.75, -4.7, (8, 2, 5), skin)
    m.cbox(body, 0, 3.5, 4.5, (7, 4, 4), skin)
    m.cbox(body, 0, 10.4, -3.5, (1, 1, 1), plain('#4a789e', -.1))
    m.cbox(body, -.35, 11.15, -3.65, (1, 1, 1), plain('#b9efff', .3))
    m.cbox(body, .5, 12.55, -3.4, (1, 1, 1), plain('#a6d9f0', .15))
    m.cbox(body, -.7, 13.9, -3.15, (1, 1, 1), plain('#e0f6ff', .3))

    for side, alias in ((-1, 'r'), (1, 'l')):
        fin = m.bone(f'wing_{alias}', body, (side * 4.5, 4.1, -.4), (0, -24 * side, -24 * side))
        m.cbox(fin, side * 6, 3.3, -.2, (4, 1, 4), flipper)
        m.cbox(fin, side * 8.1, 3.3, .3, (2, 1, 2), flipper)
    stem = m.bone('tail0', body, (0, 5.2, 5), (-22, 0, 0))
    m.cbox(stem, 0, 3.7, 7.2, (4, 3, 5), skin)
    tail = m.bone('tail1', stem, (0, 5.2, 9.4), (-12, 0, 0))
    for side in (-1, 1):
        lobe = m.bone(f'fluke_{side}', tail, (0, 5.4, 10), (0, -17 * side, 17 * side))
        m.cbox(lobe, side * 2.3, 5, 10.9, (5, 1, 4), flipper)
        m.cbox(lobe, side * 4.6, 5, 11.6, (2, 1, 3), flipper)
        m.cbox(lobe, side * 5.8, 5.1, 12.3, (1, 1, 2), flipper)
    return m
