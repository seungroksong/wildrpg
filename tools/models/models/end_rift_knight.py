"""엔드 균열의 수호기사 (보스, 위더 스켈레톤 뼈대, 크기 1.6). 흑요석 중갑, 보라 균열·면갑 발광, 어깨 위로 도는 엔드 수정, 대검."""
from kit import plate, cloth, glow, face, seams, plain, humanoid, trim
from vox import Model

OBS = '#2b2340'
DARK = '#1c1628'
VOID = '#b05cff'
CRYSTAL = '#f0a6ff'


def armor(seed):
    return seams(plate(OBS, seed), VOID, seed, 0.18, 5)


def build():
    m = Model('end_rift_knight', 'bosses', seed=13, scale=1 / 1.6)
    g = humanoid(m, 58, {'head': face(plate(DARK, 1), [(0, 6, 5, 1, VOID, True)]), 'body': armor(2), 'arm': armor(3), 'leg': armor(4)}, wide=1.3)
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    center = yb + bh - 9
    seal = m.bone('rift_seal', 'body', (0, center, -bd / 2 - 1), (0, 0, 45))
    m.box(seal, (-3.5, center - 3.5, -bd / 2 - 2), (7, 7, 2), plate('#61446e', 15, rivet=False))
    m.box(seal, (-2.5, center - 2.5, -bd / 2 - 2.6), (5, 5, 1), plain(DARK))
    m.box(seal, (-1, center - 1, -bd / 2 - 3), (2, 2, 1), glow(VOID, .15))
    for side in (-1, 1):
        skirting = m.bone(f'tasset_{side}', 'body', (side * 3, yb + 1, -bd / 2), (6, 0, 10 * side))
        m.box(skirting, (side * 3 - 2.5, yb - 6, -bd / 2 - 1.5), (5, 7, 2), trim(armor(16 + side), '#62506c'))
    # 투구 볏·뿔
    m.box('head', (-1, top, -hs / 2), (2, 4, hs), plate(OBS, 6, rivet=False))
    for side in (-1, 1):
        m.box('head', (side * (hs / 2) - (0 if side > 0 else 2), top - 6, -2), (2, 2, 3), plate(OBS, 7, rivet=False))
        m.box('head', (side * (hs / 2 + 2) - (0 if side > 0 else 2), top - 5, -1), (2, 6, 2), plate(OBS, 7, rivet=False))
        # 큰 어깨받이
        arm = f'arm_{"l" if side > 0 else "r"}'
        m.box(arm, (side * ax - aw / 2 - 3, yb + bh - 6, -aw / 2 - 3), (aw + 6, 8, aw + 6), armor(8 + side))
        crest = m.bone(f'pauldron_crest_{side}', arm, (side * ax, yb + bh + 1, 0), (0, 0, -18 * side))
        m.box(crest, (side * ax - aw / 2 - 1, yb + bh + 1.5, -aw / 2 - 1), (aw + 2, 3, aw + 2), plate('#594364', 9))
        m.box(crest, (side * (ax + 3) - 1.5, yb + bh + 4.1, -aw / 2), (3, 3, aw), plate(OBS, 17, rivet=False))
        m.box(arm, (side * ax - aw / 2 - 1, yb + 3, -aw / 2 - 1), (aw + 2, 4, aw + 2), plate(DARK, 10))
    # 대검 (오른손, 칼끝이 아래)
    sx = -ax
    sword = m.bone('sword', 'arm_r', pivot=(sx, yb + 4, -4), rot=(-9, 0, -43))
    m.box(sword, (sx - 1, yb - 2, -5), (2, 8, 2), plate('#3a2f55', 11, rivet=False))
    m.box(sword, (sx - 4, yb - 4, -6), (8, 2, 4), plate(OBS, 12, rivet=False))
    m.box(sword, (sx - 3, yb - 29, -5), (6, 25, 2), seams(plate('#59416b', 13, rivet=False), VOID, 13, 0.4, 3))
    m.box(sword, (sx - 4, yb - 10, -5.35), (1, 6, 2), plate('#9e7f9a', 18, rivet=False))
    m.box(sword, (sx + 3, yb - 25, -5.35), (1, 16, 2), plate('#9e7f9a', 19, rivet=False))
    m.box(sword, (sx - 2, yb - 32, -5), (4, 3, 2), plate('#806688', 20, rivet=False))
    m.box(sword, (sx - 1, yb - 34, -5), (2, 2, 2), glow(VOID, -.2))
    # 등 망토
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    for i, (x, y, tilt) in enumerate(((-5, 8, -10), (0, 5, 2), (5, 7, 12))):
        fold = m.bone(f'knight_cape_{i}', cape, (x, yb + bh, bd / 2), (i * 4, 0, tilt))
        m.box(fold, (x - 2.5, y, bd / 2 + .25 * i), (5, yb + bh - y, 1),
              trim(cloth('#433059', 21 + i, ragged=True), '#79628a', top=False))
    # 어깨 위로 도는 엔드 수정 조각
    orb = m.bone('orbit', 'body', pivot=(0, top - 2, 0))
    for i, (x, z, h) in enumerate([(bw / 2 + 9, 0, 5), (-bw / 2 - 9, 0, 4), (0, bw / 2 + 7, 4), (0, -bw / 2 - 7, 5)]):
        m.box(orb, (x - 1.5, top - 6 + i * 2, z - 1.5), (3, h, 3), glow(CRYSTAL))
    return m
