"""심층암 해골 군주 (보스, 스켈레톤 뼈대, 크기 1.7). 뼈 몸통 위 심층암 갑옷, 떠 있는 영혼불 왕관, 영혼불 눈, 거대한 뼈 대검."""
from kit import plain, rock, bone, glow, face, plate, humanoid, trim, cloth
from vox import Model

BONE = '#d6ccb0'
DEEP = '#4a4a52'
SOUL = '#62e6f0'
GOLD = '#917f65'


def build():
    m = Model('deepslate_skeleton_lord', 'bosses', seed=19, scale=1 / 1.7)
    g = humanoid(m, 54, {'head': face(bone(BONE, 1), [(1, 5, 3, 2, SOUL, True)], mouth=(6, 10, '#2a2a2a', 1)),
                         'body': bone(BONE, 2), 'arm': bone(BONE, 3), 'leg': bone(BONE, 4)}, wide=0.85)
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    undertone = plain('#262734')
    m.box('body', (-bw / 2 + .4, yb + 1, -bd / 2 - .7), (bw - 1, bh - 3, 1), undertone)
    m.box('body', (-bw / 2 - 1, yb + bh - 8, -bd / 2 - 1.2), (bw + 2, 8, bd + 2),
          trim(rock(DEEP, 5, 3.0), '#807568', bottom=False))
    m.box('body', (-bw / 2 - 1, yb - 4, -bd / 2 - 1), (bw + 2, 6, bd + 2), rock(DEEP, 6, 3.0, -.3))
    for side, n in ((-1, 'r'), (1, 'l')):
        x = side * ax
        m.cbox(f'arm_{n}', x, yb + bh - 5, -.25, (aw + 5, 6, aw + 4), rock(DEEP, 7 + side, 3))
        rib = m.bone(f'pauldron_rib_{n}', f'arm_{n}', (x, yb + bh - 1, -2), (0, 0, -16 * side))
        m.cbox(rib, x, yb + bh - 1, -2, (aw + 3, 3, 5), bone('#b8ad96', 9))
        m.cbox(rib, x + 3 * side, yb + bh + 1.6, -2.2, (3, 3, 3), bone(BONE, 10))
        m.cbox(f'leg_{n}', side * g['lw'] / 2, 0, -1, (g['lw'] + 2, 8, g['lw'] + 3), rock(DEEP, 12 + side, 3))
        for k in range(3):
            # 어두운 흉갑 안쪽에 노출된 갈비뼈.
            m.cbox('body', side * 2.2, yb + 4 + k * 2.3, -bd / 2 - 1.6, (4, 1, 2), bone('#b9a88c', 14 + k))
    cr = m.bone('crown', 'head', pivot=(0, top + 3, 0))
    for side in (-1, 1):
        m.cbox(cr, 0, top + 2.5, side * 5.3, (12, 2, 2), trim(plate('#47434e', 19, rivet=False), '#918069'))
        m.cbox(cr, side * 5.1, top + 2.5, 0, (2, 2, 8), plate('#47434e', 20, rivet=False))
    for x, y, z in ((-5, 5, -5), (-2, 7, -5), (2, 6, -5), (5, 5, -5), (0, 5, 5)):
        m.cbox(cr, x, top + 3.9, z, (2, y - 2, 2), rock(DEEP, 21 + int(x), 2.4))
        m.cbox(cr, x, top + y + 2.5, z, (1, 2, 1), glow(SOUL, -.18))
    cape = m.bone('cape','body', (0, yb + bh - 2, bd / 2), (5, 0, 0))
    for i, (x, y, tilt) in enumerate(((-4.25, 7, -11), (0, 11, 5), (4.3, 8, 12))):
        panel = m.bone(f'ruined_tabard_{i}',cape,(x,yb+bh-2,bd/2),(i*5,0,tilt))
        m.cbox(panel, x, y, bd/2 + 1 + i * .24, (4, yb + bh - y - 2, 1),
               trim(cloth('#413d4f', 30 + i, ragged=True), '#786a66', top=False))
    # 오른손 뼈 대검
    sw = m.bone('sword', 'arm_r', pivot=(-ax, yb + bh - 18, 0), rot=(-18, 0, -27))
    m.box(sw, (-ax - 1.5, yb + bh - 22, -1.5), (3, 6, 3), plain('#3a2f28'))
    m.box(sw, (-ax - 4, yb + bh - 24, -2), (8, 2, 4), plate(GOLD, 13, rivet=False))
    m.box(sw, (-ax - 2.5, yb + bh - 51, -1.5), (5, 27, 2), bone(BONE, 38))
    m.box(sw, (-ax - 1.5, yb + bh - 54, -1.45), (3, 3, 2), bone('#b5a78f', 39))
    m.box(sw, (-ax - .5, yb + bh - 47, -1.8), (1, 17, 1), plain('#769ca1', .16))
    m.box(sw, (-ax - .55, yb + bh - 34, -2.1), (1, 3, 1), glow(SOUL, -.35))
    return m
