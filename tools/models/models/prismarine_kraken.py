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


def build():
    m = Model('prismarine_kraken', 'bosses', seed=16, scale=1 / 1.4)
    body = m.bone('body', pivot=(0, 26, 0))
    m.box(body, (-14, 12, -14), (28, 26, 28), tiles(1))
    m.box(body, (-12, 38, -12), (24, 2, 24), tiles(2))
    # 거대한 단안: 테두리 + 흰자 + 발광 눈동자
    eye = m.bone('eye', body, pivot=(0, 25, -14))
    m.box(eye, (-8, 17, -16), (16, 16, 2), plain('#2a4c46'))
    m.box(eye, (-6, 19, -17), (12, 12, 1), plain('#e9efe4', 0.4))
    m.box(eye, (-3, 22, -18), (6, 6, 1), glow(LANTERN))
    m.box(eye, (-1, 24, -18.5), (2, 2, 1), plain('#16302c', -1))
    # 가시: 각 면에서 바깥으로
    for x, y, z, w, h, d in [(-10, 40, -6, 2, 6, 2), (6, 40, 4, 2, 5, 2), (-2, 40, 8, 2, 7, 2), (8, 40, -10, 2, 4, 2),
                             (-21, 30, -4, 7, 2, 2), (14, 22, 6, 7, 2, 2), (14, 32, -8, 6, 2, 2), (-20, 18, 8, 6, 2, 2),
                             (-6, 30, 14, 2, 2, 7), (8, 18, 14, 2, 2, 6)]:
        m.box(body, (x, y, z), (w, h, d), bone(SPIKE, int(x + y)))
    # 촉수 6개: 바닥 둘레에서 늘어지다 바깥으로 말림
    for i in range(6):
        a = i * math.pi / 3 + math.pi / 6
        x, z = math.cos(a) * 9, math.sin(a) * 9
        prev, y = body, 12
        for j, (w, ln) in enumerate([(5, 7), (4, 7), (3, 6), (2, 6)]):
            prev = m.bone(f'tentacle{i}_{j}', prev, pivot=(x, y, z), rot=(math.degrees(-math.sin(a)) * 0.35 * (j + 1) / 2, 0, math.degrees(math.cos(a)) * 0.35 * (j + 1) / 2))
            m.box(prev, (x - w / 2, y - ln, z - w / 2), (w, ln, w), tiles(10 + i * 4 + j))
            y -= ln
        m.box(prev, (x - 1, y - 2, z - 1), (2, 2, 2), glow(LANTERN, -0.4))
    return m
