"""심연의 프리즈머린 괴수 (보스, 엘더 가디언 뼈대, 크기 1.4). 프리즈머린 비늘 갑피, 해저 촉수 6개, 바다 랜턴처럼 빛나는 거대 단안."""
import math

from kit import plain, glow, bone, R
from paint import pick, form, tex_jitter, h3
from vox import Model

PRIS = R('#4f9c8c')
DARKP = R('#2f6b62')
SPIKE = '#e6dcc4'
LANTERN = '#bff6ea'


def tiles(seed):
    """프리즈머린 타일: 4칸 격자 + 타일마다 다른 톤."""
    def m(t):
        x, y, z = t.p
        a, b = (x, z) if t.face in ('top', 'bottom') else ((x, y) if t.face in ('front', 'back') else (z, y))
        if math.floor(a) % 4 == 0 or math.floor(b) % 4 == 0:
            return pick(DARKP, -0.5 + form(t, 0.3, 0.3, 0)), False
        lv = (h3(a // 4, b // 4, seed) - 0.5) * 1.4 + form(t, 0.6, 0.6, 0.2) + tex_jitter(t, seed, 0.25)
        return pick(PRIS, lv), False
    return m


def suckers(seed):
    """촉수 안쪽 빨판: 연한 원 무늬가 2칸 간격으로."""
    base = tiles(seed)

    def m(t):
        if t.face not in ('top', 'bottom') and t.fw >= 3 and t.fx == t.fw // 2 and math.floor(t.p[1]) % 2 == 0:
            return pick(R('#cfe9dc'), 0.3 + form(t, 0.2, 0.2, 0)), False
        return base(t)
    return m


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
    # 등줄기 가시
    for i, (y, z, h) in enumerate([(37, 11, 4), (46, 11, 5), (54, 9, 4), (59, 4, 3)]):
        m.box(body, (-1, y, z), (2, h, 2), bone(SPIKE, 40 + i))
    # 거대한 단안: 눈두덩 판 + 테두리 + 흰자 + 발광 홍채 + 세로 동공
    eye = m.bone('eye', body, pivot=(0, 21, -12))
    m.box(eye, (-10, 30, -14), (20, 3, 3), tiles(50))  # 눈두덩
    m.box(eye, (-9, 13, -13), (18, 17, 1), plain('#1f3d38'))
    m.box(eye, (-8, 14, -14), (16, 15, 1), plain('#e9efe4', 0.4))
    m.box(eye, (-5, 16, -15), (10, 11, 1), glow('#7ff0d8', 0.2))
    m.box(eye, (-3, 18, -15.5), (6, 7, 1), glow(LANTERN, 0.6))
    m.box(eye, (-1, 17, -16), (2, 9, 1), plain('#0d1f1c', -1.5))
    # 아래 부리
    m.box(body, (-3, 11, -6), (6, 3, 6), plain('#2a2a30', 0.3))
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
        m.box(prev, (x - 1, y - 2, z - 1), (2, 2, 2), glow(LANTERN, -0.2))
    return m
