"""폐광의 등불 망령 (보스, 벡스 뼈대, 크기 3). 녹슨 광부 헬멧, 찢어진 영혼 망토, 해골 얼굴, 영혼 랜턴과 곡괭이."""
from kit import plain, plate, cloth, glow, face, wood, bone, humanoid
from vox import Model

CLOAK = '#3a4a52'
SKULL = '#d8d2bc'
RUST = '#8c5a34'
SOUL = '#6ff0f0'
IRON = '#4a4d52'


def build():
    m = Model('lantern_wraith', 'bosses', seed=17, scale=1 / 3.0)
    g = humanoid(m, 30, {'head': face(bone(SKULL, 1), [(1, 4, 2, 2, SOUL, True)], mouth=(4, 8, '#2a2a2a', 1)),
                         'body': cloth(CLOAK, 2), 'arm': cloth(CLOAK, 3), 'leg': None}, wide=1.1, legs=False, y0=10)
    yb, bw, bh, bd, hs, top, ax, aw = g['yb'], g['bw'], g['bh'], g['bd'], g['hs'], g['top'], g['ax'], g['aw']
    # 찢어진 망토 꼬리: 아래로 좁아지며 끝이 너덜너덜
    for i, (w, y0, h) in enumerate([(bw + 4, yb - 6, 7), (bw + 2, yb - 13, 7), (bw - 2, 2, yb - 15)]):
        m.box('body', (-w / 2, y0, -bd / 2 - 1 + i), (w, h, bd + 2 - i), cloth(CLOAK, 4 + i, ragged=True, lv=-0.3 * i))
    m.box('head', (-hs / 2 - 1, top - hs - 1, -hs / 2 + 2), (hs + 2, hs - 1, hs - 1), cloth(CLOAK, 8))
    # 녹슨 광부 헬멧 + 영혼 등
    m.box('head', (-hs / 2 - 1, top - 2, -hs / 2 - 1), (hs + 2, 4, hs + 2), plate(RUST, 9))
    m.box('head', (-hs / 2 - 2, top - 2, -hs / 2 - 3), (hs + 4, 1, 3), plate(RUST, 10, rivet=False))
    m.box('head', (-1.5, top - 1, -hs / 2 - 2), (3, 3, 1), glow(SOUL))
    # 왼손: 영혼 랜턴
    lan = m.bone('lantern', 'arm_l', pivot=(ax, yb + bh - 13, -1))
    m.box(lan, (ax - 0.5, yb + bh - 17, -1.5), (1, 4, 1), plain(IRON))
    m.box(lan, (ax - 3, yb + bh - 24, -3.5), (6, 7, 6), plate(IRON, 11, rivet=False))
    m.box(lan, (ax - 2, yb + bh - 23, -4), (4, 5, 7), glow(SOUL))
    m.box(lan, (ax - 2, yb + bh - 17, -2.5), (4, 1, 4), plate(IRON, 12, rivet=False))
    # 오른손: 곡괭이
    pk = m.bone('pickaxe', 'arm_r', pivot=(-ax, yb + bh - 13, -2), rot=(-20, 0, 0))
    m.box(pk, (-ax - 0.5, yb + bh - 16, -3), (1, 20, 1), wood('#5a3d26', 13))
    m.box(pk, (-ax - 1, yb + bh + 2, -10), (2, 2, 15), plate(IRON, 14, rivet=False))
    return m
