"""강철 골렘 전차 (탈것). 두 발로 걷는 철 골렘 상체가 큰 바퀴 두 개 달린 전차를 끎. 리벳 판, 쐐기 범퍼, 전차 뒤 톱니바퀴(core 맥동),
바퀴(wheel_l/r)는 걸음에 맞춰 굴러감. 가슴 코어와 눈만 호박색 발광. 탄 사람은 전차 의자(엔티티 중심)에 앉음."""
import math

from kit import plate, glow, face, plain, wood, trim
from vox import Model

IRON = '#9aa0a8'
DARK = '#5a5e66'
AMBER = '#ffb84a'
BRASS = '#b08850'


def build():
    m = Model('golem_chariot', 'mounts', seed=34)
    body = m.bone('body', pivot=(0, 18, 0))
    # ---- 앞: 골렘 상체 (엔티티 앞쪽으로 내밀어 전차를 끎)
    m.box(body, (-6, 14, -21), (12, 10, 8), plate(IRON, 1))
    m.box(body, (-7, 22, -21), (14, 3, 8), plate(DARK, 2, rivet=False))  # 어깨 띠
    m.box(body, (-2, 17, -21.5), (4, 4, 1), glow(AMBER))  # 가슴 코어
    for side in (-1, 1):
        sx = side * 7 - (3 if side < 0 else 0)
        m.box(body, (sx, 20, -21), (3, 5, 7), plate(DARK, 3 + side))  # 어깨 보호대
        a = m.bone(f'arm_{"l" if side > 0 else "r"}', body, pivot=(side * 8.5, 22, -17))
        m.box(a, (side * 8.5 - 1.5, 10, -19), (3, 12, 4), plate(IRON, 5 + side))
        m.box(a, (side * 8.5 - 2, 8, -19.5), (4, 3, 5), plate(DARK, 7 + side, rivet=False))  # 주먹
    hd = m.bone('head', body, pivot=(0, 24, -17))
    m.box(hd, (-4, 24, -22), (8, 7, 6), face(plate(IRON, 9), [(1, 2, 2, 2, AMBER, True)]))
    m.box(hd, (-1, 25, -23), (2, 3, 1), plain(DARK))  # 코
    # 다리 2개 (걷기: leg_fl/fr)
    for n, side in (('fl', 1), ('fr', -1)):
        lg = m.bone(f'leg_{n}', None, pivot=(side * 3.5, 14, -17))
        m.box(lg, (side * 3.5 - 2.5, 0, -19.5), (5, 15, 5), plate(DARK, 10 + side))
        m.box(lg, (side * 3.5 - 3, 0, -20.5), (6, 2, 6), plate(IRON, 12 + side, rivet=False))
    # 끌채 2개 (상체 → 전차)
    for side in (-1, 1):
        m.box(body, (side * 5 - 0.5, 15, -13), (1, 1, 8), wood('#5a3a24', 14 + side))
    # ---- 뒤: 전차 (바닥판 · 옆 난간 · 앞 가림판 · 의자)
    m.box(body, (-8, 9, -6), (16, 2, 18), plate(DARK, 20))
    for side in (-1, 1):
        m.box(body, (side * 8 - (1 if side < 0 else 0), 11, -6), (1, 6, 18), trim(plate(IRON, 21 + side), BRASS))
    m.box(body, (-8, 11, -7), (16, 9, 1), trim(plate(IRON, 24), BRASS))
    for i in range(3):  # 쐐기 범퍼
        m.box(body, (-6 + i * 2, 9 + i * 2, -9 - (2 - i)), (12 - i * 4, 2, 2), plate(DARK, 25 + i, rivet=False))
    m.box(body, (-4, 11, -3), (8, 9, 7), plate('#6a3a2a', 28, rivet=False))  # 의자 (위가 엉덩이 높이)
    m.box(body, (-4, 20, 4), (8, 6, 1), plate('#6a3a2a', 29, rivet=False))  # 등받이
    # 전차 뒤 톱니바퀴
    gear = m.bone('core', body, pivot=(0, 16, 12.5))
    m.box(gear, (-4, 12, 12), (8, 8, 1), plate(BRASS, 30, rivet=False))
    for x, y, w, h in ((-1, 11, 2, 1), (-1, 20, 2, 1), (-5, 15, 1, 2), (4, 15, 1, 2)):
        m.box(gear, (x, y, 12), (w, h, 1), plate(BRASS, 31, rivet=False))
    m.box(gear, (-1, 15, 11.5), (2, 2, 2), plain('#3a3a40'))
    # 큰 바퀴 2개: 테 8조각(45°씩 돌린 뼈) + 바큇살 4개 + 축통. 축 높이 8, 반지름 8
    for side, s in ((1, 'l'), (-1, 'r')):
        cx, cy, cz = side * 10, 8, 4
        wh = m.bone(f'wheel_{s}', body, pivot=(cx, cy, cz))
        for k in range(8):
            r = m.bone(f'rim_{s}{k}', wh, pivot=(cx, cy, cz), rot=(k * 45, 0, 0))
            m.box(r, (cx - 1, cy + 6, cz - 3.5), (2, 2, 7), plate(DARK, 40 + k, rivet=False))
        for k in range(4):
            sp = m.bone(f'spoke_{s}{k}', wh, pivot=(cx, cy, cz), rot=(k * 45, 0, 0))
            m.box(sp, (cx - 0.5, cy - 6, cz - 0.5), (1, 12, 1), wood('#6b4a2f', 50 + k))
        m.box(wh, (cx - 1.5, cy - 1.5, cz - 1.5), (3, 3, 3), plate(BRASS, 60, rivet=False))
    # 갑옷 (갑옷을 입히면 보임): 전차 옆 가시 방패 + 골렘 머리 투구 볏
    arm = m.bone('armor', body, pivot=(0, 14, 0))
    for side in (-1, 1):
        x = side * 9 - (1 if side < 0 else 0)
        m.box(arm, (x, 12, -5), (1, 5, 8), trim(plate('#3a3e46', 70 + side), BRASS))
        for z in (-3, 1):
            m.box(arm, (x + side, 14, z), (1, 1, 1), plain('#d8dce4', 0.6))
    ah = m.bone('armor_head', hd, pivot=(0, 31, -19))
    m.box(ah, (-0.5, 31, -22), (1, 3, 6), plate(BRASS, 75, rivet=False))
    m.box(ah, (-4.5, 29, -22.5), (9, 1, 7), plate('#3a3e46', 76, rivet=False))
    return m
