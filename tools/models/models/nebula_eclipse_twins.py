"""성운 일식 쌍둥이 중 은빛 쪽 (보스, 스트레이 뼈대, 크기 1.4). 은 갑옷과 라벤더 망토, 초승달 후광, 별빛 지팡이."""
from kit import plain, plate, cloth, glow, face, humanoid, trim
from vox import Model

SILVER = '#b8bccb'
LAV = '#8e7ab8'
STAR = '#f0ecff'


def build():
    m = Model('nebula_eclipse_twins', 'bosses', seed=21, scale=1 / 1.4)
    g = humanoid(m, 45, {'head': face(plain('#d8d4e4'), [(1, 6, 2, 2, STAR, True)]),
                         'body': trim(plate(SILVER, 1), LAV), 'arm': plate(SILVER, 2), 'leg': plate(SILVER, 3, lv=-0.3)})
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    cape = m.bone('cape', 'body', pivot=(0, yb + bh, bd / 2))
    m.box(cape, (-bw / 2 - 1, 3, bd / 2), (bw + 2, yb + bh - 3, 1), cloth(LAV, 4, ragged=True))
    m.box('head', (-hs / 2 - 1, top - 3, -hs / 2 - 1), (hs + 2, 4, hs + 2), cloth(LAV, 5))
    # 초승달 후광 (등 뒤에 떠 있음)
    halo = m.bone('orbit', 'head', pivot=(0, top - 2, hs / 2 + 3))
    for x, y in ((-6, 0), (-7, 3), (-6, 6), (-4, 8), (-1, 9), (2, 9), (4, 8)):
        m.box(halo, (x, top - 6 + y, hs / 2 + 2), (2, 2, 1), glow(STAR, 0.2))
    st = m.bone('staff', 'arm_r', pivot=(-ax, yb + bh - 13, 0))
    m.box(st, (-ax - 0.5, 0, -3), (1, yb + bh + 2, 1), plate(SILVER, 6, rivet=False))
    m.box(st, (-ax - 1.5, yb + bh + 2, -4), (3, 3, 3), glow(STAR))
    return m
