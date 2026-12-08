"""엔드 균열의 수호기사 (보스, 위더 스켈레톤 뼈대, 크기 1.6). 흑요석 중갑, 보라 균열·면갑 발광, 어깨 위로 도는 엔드 수정, 대검."""
from kit import plate, cloth, glow, face, seams, plain, humanoid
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
    # 가슴 룬 (X) + 허리 갑주 치마
    for i in range(6):
        for sx in (-1, 1):
            m.box('body', (sx * (i - 2.5) - 0.5, yb + bh - 6 - i, -bd / 2 - 1), (1, 1, 1), glow(VOID))
    m.box('body', (-bw / 2 - 1, yb - 6, -bd / 2 - 1), (bw + 2, 7, bd + 2), armor(5))
    # 투구 볏·뿔
    m.box('head', (-1, top, -hs / 2), (2, 4, hs), plate(OBS, 6, rivet=False))
    for side in (-1, 1):
        m.box('head', (side * (hs / 2) - (0 if side > 0 else 2), top - 6, -2), (2, 2, 3), plate(OBS, 7, rivet=False))
        m.box('head', (side * (hs / 2 + 2) - (0 if side > 0 else 2), top - 5, -1), (2, 6, 2), plate(OBS, 7, rivet=False))
        # 큰 어깨받이
        arm = f'arm_{"l" if side > 0 else "r"}'
        m.box(arm, (side * ax - aw / 2 - 3, yb + bh - 6, -aw / 2 - 3), (aw + 6, 8, aw + 6), armor(8 + side))
        m.box(arm, (side * ax - aw / 2 - 1, yb + bh + 2, -aw / 2 - 1), (aw + 2, 2, aw + 2), plate(DARK, 9))
        m.box(arm, (side * ax - aw / 2 - 1, yb + 3, -aw / 2 - 1), (aw + 2, 4, aw + 2), plate(DARK, 10))
    # 대검 (오른손, 칼끝이 아래)
    sx = -ax
    sword = m.bone('sword', 'arm_r', pivot=(sx, yb + 4, -4))
    m.box(sword, (sx - 1, yb - 2, -5), (2, 8, 2), plate('#3a2f55', 11, rivet=False))
    m.box(sword, (sx - 4, yb - 4, -6), (8, 2, 4), plate(OBS, 12, rivet=False))
    m.box(sword, (sx - 2, yb - 40, -5), (4, 36, 2), seams(plate('#3c3352', 13, rivet=False), VOID, 13, 0.6, 3))
    m.box(sword, (sx - 1, yb - 42, -5), (2, 2, 2), glow(VOID))
    # 등 망토
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    m.box(cape, (-bw / 2, 6, bd / 2), (bw, yb + bh - 6, 1), cloth('#3a1f5c', 14, ragged=True))
    # 어깨 위로 도는 엔드 수정 조각
    orb = m.bone('orbit', 'body', pivot=(0, top - 2, 0))
    for i, (x, z, h) in enumerate([(bw / 2 + 9, 0, 5), (-bw / 2 - 9, 0, 4), (0, bw / 2 + 7, 4), (0, -bw / 2 - 7, 5)]):
        m.box(orb, (x - 1.5, top - 6 + i * 2, z - 1.5), (3, h, 3), glow(CRYSTAL))
    return m
