"""별빛 해파리 (펫, 둥실). 라벤더·민트 그라데이션 우산 갓, 리본 촉수 4개, 갓 속 별 코어만 연노랑 발광."""
from kit import plain, glow, R
from paint import pick, form, tex_jitter
from vox import Model

LAV = R('#b8a0e0')
MINT = R('#a0e8d0')


def bell(t):
    k = (t.p[1] - 7) / 5
    r = LAV if k > 0.5 else MINT
    return pick(r, form(t, 0.6, 0.5, 0.3) + tex_jitter(t, 1, 0.2) + k), False


def build():
    m = Model('star_jellyfish', 'pets', seed=47)
    body = m.bone('body', pivot=(0, 9, 0))
    m.box(body, (-4, 7, -4), (8, 4, 8), bell)
    m.box(body, (-3, 11, -3), (6, 1, 6), bell)
    m.box(body, (-5, 6, -5), (10, 1, 10), bell)
    core = m.bone('core', body, pivot=(0, 8.5, 0))
    m.box(core, (-1.5, 7, -1.5), (3, 3, 3), glow('#fff4a0'))
    for i, (x, z) in enumerate(((-2.5, -2.5), (1.5, -2.5), (-2.5, 1.5), (1.5, 1.5))):
        prev, y = body, 6
        for j in range(2):
            prev = m.bone(f'tentacle{i}_{j}', prev, pivot=(x + 0.5, y, z + 0.5))
            m.box(prev, (x, y - 3, z + 0.25), (1, 3, 0.5), plain('#d8c8f0' if j == 0 else '#c8f0e4', 0.4))
            y -= 3
    return m
