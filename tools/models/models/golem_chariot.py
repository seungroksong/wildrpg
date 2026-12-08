"""강철 골렘 전차 (탈것). 철 판 리벳 갑판, 앞 쐐기 범퍼, 등 뒤 톱니바퀴(core 로 맥동). 앞 코어와 눈만 호박색 발광."""
from kit import plate, glow, face, quad, plain
from vox import Model

IRON = '#9aa0a8'
DARK = '#5a5e66'
AMBER = '#ffb84a'


def build():
    m = Model('golem_chariot', 'mounts', seed=34)
    g = quad(m, {'body': plate(IRON, 1), 'leg': plate(DARK, 2), 'head': face(plate(IRON, 3), [(1, 2, 2, 2, AMBER, True)])},
             bw=14, bh=9, bl=20, lh=12, lw=5, head=(8, 6, 4), head_y=18, head_z=-10, leg_in=0)
    top = g['top']
    m.box('body', (-7.5, top, -9.5), (15, 1, 19), plate(DARK, 4, rivet=False))
    # 쐐기 범퍼
    for i in range(3):
        m.box('body', (-6 + i * 1.5, 10 + i, -13 - (2 - i) * 1.5), (12 - i * 3, 2, 3), plate(DARK, 5 + i, rivet=False))
    m.box('body', (-2, 15, -10.5), (4, 4, 1), glow(AMBER))
    # 등 뒤 톱니바퀴
    gear = m.bone('core', 'body', pivot=(0, top + 4, 9))
    m.box(gear, (-4, top, 8.5), (8, 8, 1), plate('#b08850', 8, rivet=False))
    for x, y in ((-1, -1), (-1, 8), (-5, 3.5), (4, 3.5)):
        m.box(gear, (x, top + y, 8.5), (2, 1, 1) if y in (-1, 8) else (1, 2, 1), plate('#b08850', 9, rivet=False))
    m.box(gear, (-1, top + 3, 8), (2, 2, 2), plain('#3a3a40'))
    # 의자
    m.box('body', (-4, top + 1, -2), (8, 1, 7), plate('#6a3a2a', 10, rivet=False))
    m.box('body', (-4, top + 2, 4), (8, 4, 1), plate('#6a3a2a', 11, rivet=False))
    return m
