"""성운 일식 쌍둥이 중 흑금 쪽 (보스, 위더 스켈레톤 뼈대, 크기 1.7). 흑요석 갑옷과 금장, 일식 고리 후광, 양손 대검."""
from kit import plain, plate, cloth, glow, face, humanoid, trim, rock, seams, Scaled
from vox import Model

OBS = '#2c2436'
GOLD = '#d0a848'
CORONA = '#ffc870'


def build():
    m0 = Model('eclipse_twin', 'bosses', seed=22, scale=1 / 1.7)
    m = Scaled(m0, 1.7 / 1.4)  # 보스 크기를 1.4→1.7 로 키움: 픽셀 수를 늘려 도트 크기 유지
    armor = trim(seams(rock(OBS, 1, 3.5), CORONA, 1, 0.15), GOLD)
    g = humanoid(m, 54, {'head': face(plate(OBS, 2), [(1, 6, 3, 1, CORONA, True)]),
                         'body': armor, 'arm': plate(OBS, 3), 'leg': plate(OBS, 4, lv=-0.3)}, wide=1.15)
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    for side, n in ((-1, 'r'), (1, 'l')):
        m.box(f'arm_{n}', (side * ax - aw / 2 - 2, yb + bh - 5, -aw / 2 - 2), (aw + 4, 6, aw + 4), trim(plate(OBS, 5 + side), GOLD, top=False))
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    m.box(cape, (-bw / 2 - 1, 4, bd / 2), (bw + 2, yb + bh - 4, 1), cloth('#3a1e2a', 7, ragged=True))
    # 일식 고리: 검은 원판 + 금빛 테두리
    ring = m.bone('orbit', 'head', pivot=(0, top - 3, hs / 2 + 4))
    m.box(ring, (-6, top - 9, hs / 2 + 4), (12, 12, 1), plain('#141018', -1))
    for x, y, w, h in ((-7, -10, 14, 1), (-7, 3, 14, 1), (-7, -9, 1, 12), (6, -9, 1, 12)):
        m.box(ring, (x, top + y, hs / 2 + 3.5), (w, h, 1), glow(CORONA, 0.2))
    sw = m.bone('sword', 'arm_r', pivot=(-ax, yb + bh - 16, 0), rot=(-60, 0, 0))
    m.box(sw, (-ax - 1, yb + bh - 21, -1), (2, 5, 2), plain('#3a2f28'))
    m.box(sw, (-ax - 4, yb + bh - 23, -1.5), (8, 2, 3), plate(GOLD, 8, rivet=False))
    m.box(sw, (-ax - 2, yb + bh - 50, -0.5), (4, 27, 1), plate(OBS, 9, rivet=False))
    m.box(sw, (-ax - 0.5, yb + bh - 48, -1), (1, 24, 2), glow(CORONA, -0.4))
    # 보스 실루엣: 흑요석 박쥐 날개 (고정), 날개 뼈 끝만 금빛
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'wingc_{s}', 'body', pivot=(side * 2, yb + bh - 2, bd / 2), rot=(0, -25 * side, 20 * side))
        m.box(w, (2 if side > 0 else -22, yb + bh - 2, bd / 2 + 0.5), (20, 2, 1), plate(OBS, 30, rivet=False))
        for k in range(4):
            ln = 18 - k * 4
            m.box(w, (2 if side > 0 else -2 - ln, yb + bh - 4 - 3 * k, bd / 2 + 0.5), (ln, 3, 1), cloth('#3a1e2a', 31 + k))
        m.box(w, (21 if side > 0 else -23, yb + bh - 2, bd / 2), (2, 2, 2), glow(CORONA, -0.2))
    return m0
