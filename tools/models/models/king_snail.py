"""왕 달팽이 (탈것). 소용돌이 무늬 큰 껍질 위 나무 의자 안장, 이끼·버섯 장식, 반딧불 점 2~3개만 은은히 발광."""
import math

from kit import plain, wood, glow, face, R
from paint import pick, form, tex_jitter
from vox import Model

SHELL = R('#b0703a')
BODY = '#b8c890'


def swirl(t):
    x, y, z = t.p
    a, b = (z, y - 16) if t.face in ('west', 'east') else (x, y - 16)
    r = math.hypot(a, b)
    ang = math.atan2(b, a)
    band = math.sin(r * 1.3 - ang * 1.0)
    return pick(SHELL, band * 0.9 + form(t, 0.5, 0.5, 0.3) + tex_jitter(t, 4, 0.2)), False


def build():
    m = Model('king_snail', 'mounts', seed=36)
    body = m.bone('body', pivot=(0, 4, 0))
    m.box(body, (-5, 0, -14), (10, 6, 28), plain(BODY, 0, j=0.3))
    m.box(body, (-6, 0, -12), (12, 1, 24), plain(BODY, -0.6))
    shell = m.bone('cap', body, pivot=(0, 6, 3))
    m.box(shell, (-6, 6, -6), (12, 14, 16), swirl)
    m.box(shell, (-5, 20, -4), (10, 2, 12), swirl)
    # 이끼·버섯·반딧불
    m.box(shell, (-6.5, 18, 0), (13, 2, 9), plain('#5a8a3a', 0, j=0.4))
    m.box(shell, (3, 20, 6), (2, 2, 2), plain('#e0d0b0'))
    m.box(shell, (2, 22, 5), (4, 1, 4), plain('#c85040', 0.2))
    for x, y, z in ((-6.5, 14, 2), (6, 11, -2), (-3, 22.5, 8)):
        m.box(shell, (x, y, z), (0.5, 1, 1), glow('#e8f060'))
    # 의자 안장
    m.box(shell, (-4, 22, -4), (8, 1, 7), wood('#8a5a34', 5))
    m.box(shell, (-4, 23, 2), (8, 4, 1), wood('#8a5a34', 6))
    hd = m.bone('head', body, pivot=(0, 6, -12))
    m.box(hd, (-4, 4, -17), (8, 8, 6), face(plain(BODY, 0.3), [(1, 4, 2, 2, '#2a2a30', False)]))
    for side in (-1, 1):
        ant = m.bone(f'antenna_{"l" if side > 0 else "r"}', hd, pivot=(side * 2, 12, -14), rot=(-20, 0, side * -15))
        m.box(ant, (side * 2 - 0.5, 12, -14.5), (1, 6, 1), plain(BODY, 0.2))
        m.box(ant, (side * 2 - 1, 18, -15), (2, 2, 2), plain(BODY, 0.5))
    return m
