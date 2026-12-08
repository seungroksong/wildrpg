"""심층암 해골 군주 (보스, 스켈레톤 뼈대, 크기 1.7). 뼈 몸통 위 심층암 갑옷, 떠 있는 영혼불 왕관, 영혼불 눈, 거대한 뼈 대검."""
from kit import plain, rock, bone, glow, face, plate, humanoid, trim
from vox import Model

BONE = '#d6ccb0'
DEEP = '#4a4a52'
SOUL = '#62e6f0'
GOLD = '#c9a24a'


def build():
    m = Model('deepslate_skeleton_lord', 'bosses', seed=19, scale=1 / 1.7)
    g = humanoid(m, 54, {'head': face(bone(BONE, 1), [(1, 5, 3, 2, SOUL, True)], mouth=(6, 10, '#2a2a2a', 1)),
                         'body': bone(BONE, 2), 'arm': bone(BONE, 3), 'leg': bone(BONE, 4)}, wide=0.85)
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    # 심층암 흉갑 + 어깨 + 허리 천
    m.box('body', (-bw / 2 - 1, yb + bh - 10, -bd / 2 - 1), (bw + 2, 10, bd + 2), trim(rock(DEEP, 5, 3.0), GOLD, bottom=False))
    m.box('body', (-bw / 2 - 1, yb - 4, -bd / 2 - 1), (bw + 2, 6, bd + 2), rock(DEEP, 6, 3.0, -0.3))
    for side, n in ((-1, 'r'), (1, 'l')):
        m.box(f'arm_{n}', (side * ax - aw / 2 - 2, yb + bh - 4, -aw / 2 - 2), (aw + 4, 5, aw + 4), trim(rock(DEEP, 7 + side, 3.0), GOLD, top=False))
        m.box(f'leg_{n}', (side * g['lw'] / 2 - g['lw'] / 2 - 1, 0, -g['lw'] / 2 - 1), (g['lw'] + 2, 6, g['lw'] + 2), rock(DEEP, 9 + side, 3.0))
    # 떠 있는 왕관
    cr = m.bone('crown', 'head', pivot=(0, top + 3, 0))
    m.box(cr, (-hs / 2, top + 2, -hs / 2), (hs, 2, hs), plate(GOLD, 11, rivet=False))
    for x in (-hs / 2, -1, hs / 2 - 2):
        m.box(cr, (x, top + 4, -hs / 2), (2, 3, 2), plate(GOLD, 12, rivet=False))
        m.box(cr, (x + 0.5, top + 7, -hs / 2 + 0.5), (1, 2, 1), glow(SOUL))
    # 오른손 뼈 대검
    sw = m.bone('sword', 'arm_r', pivot=(-ax, yb + bh - 18, 0), rot=(-60, 0, 0))
    m.box(sw, (-ax - 1.5, yb + bh - 22, -1.5), (3, 6, 3), plain('#3a2f28'))
    m.box(sw, (-ax - 4, yb + bh - 24, -2), (8, 2, 4), plate(GOLD, 13, rivet=False))
    m.box(sw, (-ax - 2.5, yb + bh - 54, -1), (5, 30, 2), bone(BONE, 14))
    m.box(sw, (-ax - 0.5, yb + bh - 50, -1.5), (1, 24, 3), glow(SOUL, -0.3))
    return m
