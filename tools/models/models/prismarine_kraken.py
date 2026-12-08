"""심연의 프리즈머린 괴수 (보스, 엘더 가디언 뼈대, 크기 1.4). 프리즈머린 비늘 갑피, 해저 촉수 6개, 바다 랜턴처럼 빛나는 거대 단안."""
import math

from kit import plain, glow, bone, R
from paint import pick, form, tex_jitter, h3
from vox import Model

PRIS = R('#4f9c8c')
DARKP = R('#2f6b62')
SPIKE = '#e6dcc4'
LANTERN = '#bff6ea'
OPAL = R('#91cdb6')
ABYSS = R('#203d46')


def tiles(seed):
    """프리즈머린 타일: 4칸 격자 + 타일마다 다른 톤."""
    def m(t):
        x, y, z = t.p
        a, b = (x, z) if t.face in ('top', 'bottom') else ((x, y) if t.face in ('front', 'back') else (z, y))
        row = math.floor(b / 3)
        column = math.floor((a + (row % 2) * 2) / 5)
        u = (a + (row % 2) * 2) % 5
        v = b % 3
        if (v < 1 and (u < 1 or u > 4)) or v > 2:
            return pick(DARKP, -.5 + form(t, .3, .3, 0)), False
        lv = (h3(column, row, seed) - .5) * 1.3 + form(t, .6, .6, .2) + tex_jitter(t, seed, .22)
        return pick(OPAL if u > 3 and h3(column, row, seed + 12) > .7 else PRIS, lv), False
    return m


def suckers(seed):
    """촉수 안쪽 빨판: 연한 원 무늬가 2칸 간격으로."""
    base = tiles(seed)

    def m(t):
        if t.face not in ('top', 'bottom') and t.fw >= 3 and t.fx == t.fw // 2 and math.floor(t.p[1]) % 2 == 0:
            return pick(R('#cfe9dc'), 0.3 + form(t, 0.2, 0.2, 0)), False
        return base(t)
    return m


def lantern_eye(t):
    x, y, _ = t.p
    y -= 21.5
    edge = (x / 8.7) ** 2 + (y / 6.8) ** 2
    if edge > 1:
        return None
    if t.face != 'front' or edge > .79:
        return pick(ABYSS, .15), False
    if (x / 1.25) ** 2 + (y / 5.4) ** 2 < 1:
        return (13, 30, 40), False
    if (x / 4.5) ** 2 + (y / 5.5) ** 2 < 1:
        return pick(OPAL, 1.7 - .11 * abs(y)), True
    return pick(OPAL, .75 - .25 * abs(y)), False


def build():
    m = Model('prismarine_kraken', 'bosses', seed=16, scale=1 / 1.4)
    body = m.bone('body', pivot=(0, 26, 0))
    # 머리(눈 달린 앞쪽 덩어리) + 뒤로 기울어 솟은 외투막(맨틀) 4단
    m.box(body, (-12, 14, -12), (24, 14, 22), tiles(1))
    for i, (w, h, d, y, z) in enumerate([(20, 9, 20, 28, -9), (16, 9, 18, 37, -6), (11, 8, 14, 46, -2), (6, 5, 8, 54, 2)]):
        m.box(body, (-w / 2, y, z), (w, h, d), tiles(2 + i))
    # 맨틀 옆 지느러미 (얇은 판, 끝이 빛나는 줄)
    for side in (-1, 1):
        f = m.bone(f'fin_{"l" if side > 0 else "r"}', body, pivot=(side * 8, 44, 4), rot=(0, 0, side * 25))
        m.box(f, (side * 8 - (0 if side > 0 else 10), 40, 0), (10, 10, 1), tiles(30 + side))
        m.box(f, (side * 8 + (9 if side > 0 else -10), 40, 0), (1, 10, 1), glow(LANTERN, -0.3))
        for i, (dx, y, z, w, h, angle) in enumerate(((8, 22, -4, 4, 6, 17), (10, 19, -2, 4, 8, 29), (11, 17, 0, 3, 7, 47))):
            cheek = m.bone(f'gill_{side}_{i}', body, (side * dx, y, z), (8, 11 * side, angle * side))
            m.cbox(cheek, side * dx, y, z, (w, h, 2), tiles(60 + i))
            m.cbox(cheek, side * dx, y - 1, z + .13, (w - 2, 2, 1), plain('#429385', .2))
    # 등줄기 가시
    for i, (y, z, h) in enumerate([(37, 11, 4), (46, 11, 5), (54, 9, 4), (59, 4, 3)]):
        m.box(body, (-1, y, z), (2, h, 2), bone(SPIKE, 40 + i))
    eye = m.bone('eye', body, pivot=(0, 21, -12))
    m.box(eye, (-9, 14.5, -13.2), (18, 14, 2), lantern_eye)
    for side in (-1, 1):
        lid = m.bone(f'eye_brow_{side}', eye, (side * 3.5, 28, -13), (0, 0, 19 * side))
        m.cbox(lid, side * 4.3, 26.9, -12.4, (9, 3, 4), tiles(50))
        m.cbox(eye, side * 7, 16, -12.8, (4, 3, 3), tiles(51))
    m.cbox(body, 0, 10.4, -8.25, (6, 4, 6), plain('#485054', .2))
    m.cbox(body, 0, 11, -11, (3, 3, 3), bone('#a3aa91', 55))
    # 촉수 6개 × 5마디: 둘레에서 늘어지다 바깥으로 갈수록 크게 말려 끝이 위로
    segs = [(6, 7, 10), (5, 7, 14), (4, 6, 18), (3, 6, 24), (2, 5, 30)]
    for i in range(6):
        a = i * math.pi / 3 + math.pi / 6
        x, z = math.cos(a) * 8, math.sin(a) * 8 - 1
        prev, y = body, 14
        for j, (w, ln, deg) in enumerate(segs):
            k = deg / 57.3
            prev = m.bone(f'tentacle{i}_{j}', prev, pivot=(x, y, z), rot=(math.degrees(-math.sin(a)) * k, 0, math.degrees(math.cos(a)) * k))
            m.box(prev, (x - w / 2, y - ln, z - w / 2), (w, ln, w), suckers(10 + i * 5 + j))
            y -= ln
        m.box(prev, (x - .65, y - 2, z - .65), (1, 3, 1), plain('#90baae', .5))
    return m
