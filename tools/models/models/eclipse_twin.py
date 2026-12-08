"""성운 일식 쌍둥이 중 흑금 쪽 (보스, 위더 스켈레톤 뼈대, 크기 1.7). 흑요석 갑옷과 금장, 일식 고리 후광, 양손 대검."""
from kit import R, plain, plate, cloth, glow, face, humanoid, trim, rock, seams, Scaled
from paint import form, pick
from vox import Model

OBS = '#3b2d43'
GOLD = '#d0a848'
CORONA = '#ffc870'


def corona(t):
    x, y = t.fx + .5 - t.fw / 2, t.fy + .5 - t.fh / 2
    if t.face not in ('front', 'back'):
        return None
    r2 = x * x + y * y
    if r2 > 80:
        return None
    if r2 > 48:
        shine = r2 > 62 and (abs(x) < 1 or 1 < abs(y) < 3.5)
        return pick(R(CORONA), .6 if shine else -.55 + form(t, .5, .5, .3)), shine
    return pick(R('#261c36'), -1.2 + form(t, .4, .4, .15)), False


def build():
    m0 = Model('eclipse_twin', 'bosses', seed=22, scale=1 / 1.7)
    m = Scaled(m0, 1.7 / 1.4)  # 보스 크기를 1.4→1.7 로 키움: 픽셀 수를 늘려 도트 크기 유지
    armor = trim(seams(rock(OBS, 1, 3.5), CORONA, 1, 0.15), GOLD)
    g = humanoid(m, 49, {'head': face(plate(OBS, 2), [(1, 6, 3, 1, CORONA, True)]),
                         'body': armor, 'arm': plate(OBS, 3), 'leg': plate(OBS, 4, lv=-0.3)}, wide=1.1)
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    for side, n in ((-1, 'r'), (1, 'l')):
        x = side * ax
        pauldron = m.bone(f'eclipse_guard_{n}', f'arm_{n}', (x, yb + bh - 3, 0), (0, 0, -14 * side))
        m.box(pauldron, (x - aw / 2 - 1.5, yb + bh - 5, -aw / 2 - 1.5), (aw + 3, 6, aw + 3),
              trim(plate(OBS, 5 + side), GOLD, top=False))
        m.box(pauldron, (x - 1.5, yb + bh + .75, -2), (3, 4, 4), plate('#65445b', 7, rivet=False))
        m.box('head', (side * (hs / 2 + .45) - 1, top - 3, -3.9), (2, 7, 3), plate('#5b4557', 8, rivet=False))
    m.box('head', (-hs / 2 -.6, top - 2.8, -hs / 2 -.5), (hs + 1, 3, hs + 1),
          trim(plate('#4a364c', 9, rivet=False), GOLD))
    ring = m.bone('eclipse_halo', 'head', (0, top + 1, hs / 2 + 3))
    m.box(ring, (-9, top - 3, hs / 2 + 3), (18, 18, 1), corona)
    jewel = m.bone('eclipse_seal', 'body', (0, yb + bh - 8, -bd / 2), (0, 0, 45))
    m.box(jewel, (-2.7, yb + bh - 10.5, -bd / 2 - 1.5), (5, 5, 1), plate(GOLD, 11, rivet=False))
    m.box(jewel, (-1.6, yb + bh - 9.45, -bd / 2 - 2), (3, 3, 1), plain('#392438'))
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    for i, x in enumerate((-4, 0, 4)):
        y = 4 + abs(x) / 2
        mantle = m.bone(f'eclipse_train_{i}', cape, (x, yb + bh, bd / 2), (5 + i * 5, 0, x * 2))
        m.box(mantle, (x - 2.1, y, bd / 2 + i * .4), (4, yb + bh - y, 1),
              trim(cloth('#4a2839', 14 + i, ragged=True), '#966853', top=False))
    sw = m.bone('sword', 'arm_r', pivot=(-ax, yb + bh - 16, -2), rot=(-25, 0, -29))
    m.box(sw, (-ax - 1, yb + bh - 21, -3), (2, 5, 2), plain('#5a413f'))
    m.box(sw, (-ax - 4, yb + bh - 23, -3.4), (8, 2, 3), plate(GOLD, 18, rivet=False))
    m.box(sw, (-ax - 2.5, yb + bh - 47.5, -3), (5, 25, 1), plate('#533854', 19, rivet=False))
    m.box(sw, (-ax - 1.5, yb + bh - 51, -2.9), (3, 4, 1), plate(OBS, 20, rivet=False))
    m.box(sw, (-ax - .5, yb + bh - 43, -3.45), (1, 14, 1), plain(GOLD, .13))
    for side, alias in ((-1, 'r'), (1, 'l')):
        wy, z = yb + bh - 3, bd / 2 + 1
        wing = m.bone(f'wingc_{alias}', 'body', (side * 3, wy, z), (5, 15 * side, 18 * side))
        for k, (x, dy, length, angle) in enumerate(((5, 1, 17, 23), (4, -1, 14, 11), (4, -3, 11, 1), (3, -5, 8, -16))):
            y = wy + dy
            rib = m.bone(f'eclipse_rib_{alias}_{k}', wing, (side * x, y, z + k * .2), (0, 0, angle * side))
            start = x if side > 0 else -x - length
            m.box(rib, (start, y, z + k * .2), (length, 2, 2), plate(OBS, 23 + k, rivet=False))
            inset = x if side > 0 else -x - length + 3
            m.box(rib, (inset, y - 2.25, z + k * .2 + .45), (length - 3, 3, 1),
                  trim(cloth('#6b3d56', 29 + k), '#986554', top=False))
            if k < 2:
                tip = x + length - 1 if side > 0 else -x - length
                m.box(rib, (tip, y - 2.5, z + k * .2 + .6), (1, 3, 1), plain(GOLD, .4))
    return m0
