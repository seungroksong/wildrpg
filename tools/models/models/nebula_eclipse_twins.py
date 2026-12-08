"""성운 일식 쌍둥이 중 은빛 쪽 (보스, 스트레이 뼈대, 크기 1.7). 은 갑옷과 라벤더 망토, 초승달 후광, 별빛 지팡이."""
from kit import R, plain, plate, cloth, glow, face, humanoid, trim, Scaled
from paint import form, pick
from vox import Model

SILVER = '#b8bccb'
LAV = '#8e7ab8'
SHADOW = '#655982'
STAR = '#f0ecff'


def crescent(t):
    x, y = t.fx + .5 - t.fw / 2, t.fy + .5 - t.fh / 2
    if t.face in ('front', 'back'):
        if x * x + y * y >= 77 or (x - 4) ** 2 + (y + 2) ** 2 < 52:
            return None
        shine = ((x + y) % 5 == 0)
        return pick(R(STAR if shine else LAV), form(t, .55, .5, .3) + .35), shine
    return None


def build():
    m0 = Model('nebula_eclipse_twins', 'bosses', seed=21, scale=1 / 1.7)
    m = Scaled(m0, 1.7 / 1.4)  # 보스 크기를 1.4→1.7 로 키움: 픽셀 수를 늘려 도트 크기 유지
    g = humanoid(m, 49, {'head': face(plain('#d8d4e4'), [(1, 6, 2, 2, STAR, True)]),
                         'body': trim(plate(SILVER, 1), LAV), 'arm': plate(SILVER, 2), 'leg': plate(SILVER, 3, lv=-0.3)})
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    for side, alias in ((-1, 'r'), (1, 'l')):
        x = side * ax
        armor = m.bone(f'nebula_guard_{alias}', f'arm_{alias}', (x, yb + bh - 2, 0), (0, 0, -14 * side))
        m.box(armor, (x - aw / 2 - 1, yb + bh - 5, -aw / 2 - 1), (aw + 2, 5, aw + 2),
              trim(plate(SILVER, 5), SHADOW))
        m.box(armor, (x - 2, yb + bh - 1, -2), (4, 4, 4), plate('#c7b9de', 6, rivet=False))
        m.box(f'arm_{alias}', (x - aw / 2 - .4, yb + 3, -aw / 2 - .5), (aw + 1, 3, aw + 1),
              trim(plate(SHADOW, 7), SILVER, top=False))
    m.box('head', (-hs / 2 - 1, top - 3, -hs / 2 - .6), (hs + 2, 4, hs + 2),
          trim(plate(SHADOW, 8, rivet=False), '#c8bbdc'))
    for side in (-1, 1):
        m.box('head', (side * (hs / 2 + .8) - .8, top - 4, -3.8), (2, 7, 3), plate(SILVER, 9, rivet=False))
    halo = m.bone('nebula_halo', 'head', (0, top + 1, hs / 2 + 3), (0, 0, -12))
    m.box(halo, (-9, top - 3, hs / 2 + 3), (18, 18, 1), crescent)
    m.box(halo, (5.4, top + 7.8, hs / 2 + 3), (1, 3, 1), glow(STAR, .15))
    m.box(halo, (4.3, top + 8.85, hs / 2 + 2.8), (3, 1, 1), plate('#e2d9f1', 10, rivet=False))
    jewel = m.bone('nebula_seal', 'body', (0, yb + bh - 8, -bd / 2), (0, 0, 45))
    m.box(jewel, (-2.5, yb + bh - 10.5, -bd / 2 - 1.4), (5, 5, 1), plate(SHADOW, 11, rivet=False))
    m.box(jewel, (-1.25, yb + bh - 9.25, -bd / 2 - 1.9), (2, 2, 1), glow('#cbbdff', -.15))
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    for i, x in enumerate((-4, 0, 4)):
        fall = m.bone(f'lavender_train_{i}', cape, (x, yb + bh, bd / 2), (7 + i * 3, 0, x * 2))
        y = 4 + abs(x) / 2
        m.box(fall, (x - 2, y, bd / 2 + .4 * i), (4, yb + bh - y, 1),
              trim(cloth(LAV if i % 2 else SHADOW, 12 + i, ragged=True), SILVER, top=False))
    st = m.bone('staff', 'arm_r', pivot=(-ax, yb + bh - 13, -3), rot=(-1, 0, -11))
    m.box(st, (-ax - .5, 1, -4), (1, yb + bh + 4, 1), plate(SILVER, 17, rivet=False))
    y = yb + bh + 6
    m.box(st, (-ax - .5, y - 1, -4), (1, 6, 1), glow(STAR, -.12))
    m.box(st, (-ax - 2.5, y + .8, -4.2), (5, 2, 1), plate('#b3a4d4', 18, rivet=False))
    for side, alias in ((-1, 'r'), (1, 'l')):
        wy, z = yb + bh - 3, bd / 2 + 1
        wing = m.bone(f'wingc_{alias}', 'body', (side * 3, wy, z), (6, 17 * side, 16 * side))
        for k, (x, dy, length, angle) in enumerate(((5, 1, 17, 22), (5, -1, 16, 12), (4, -3, 14, 2), (4, -5, 11, -10), (3, -7, 8, -23))):
            y = wy + dy
            feather = m.bone(f'nebula_feather_{alias}_{k}', wing, (side * x, y, z + .14 * k), (0, 0, angle * side))
            start = x if side > 0 else -x-length
            m.box(feather, (start, y, z + .14 * k), (length, 3, 1), plate(SILVER if k < 2 else '#9c97bb', 22 + k, rivet=False))
            inner = x if side > 0 else -x - length + 3
            m.box(feather, (inner, y + .25, z + .14 * k - .7), (length - 3, 1, 1), plain(STAR, .16))
    return m0
