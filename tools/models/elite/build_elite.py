"""정예 몹 장식: 머리 위 특성 왕관 + 발밑 특성 고리 (특성 5종).
python build_elite.py → assets/wildrpg/{items,models/item,textures/item}/elite/<특성>_crown|_ring + design/models/elite/ 미리보기.
좌표는 아이템 모델 그대로, 가운데 (8, 8, 8). 게임에서는 몹 머리 위/발밑에 돌려 가며 그림 (EliteLookRenderer)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'weapons'))
from wkit import Mat, Weapon, export  # noqa: E402

AFFIX = ['fire', 'frost', 'thorns', 'vampire', 'swift']


def W(name, mats):
    w = Weapon(name, name, mats, folder='elite', preview='elite')
    w.display = {'fixed': {'rotation': [0, 0, 0], 'scale': [1, 1, 1]}}
    return w


def band(w, mat, r=4.4, y=6.0, h=1.6, t=1.0):
    """왕관 띠 (사각 고리) + 가운데 4면 보석 자리."""
    w.ring((8, y + h / 2, 8), r, t, mat)
    # 고리는 높이 t 라서 h 만큼 한 층 더
    if h > t:
        w.ring((8, y + h - t / 2, 8), r, t, mat)


def around(n, r, start=0):
    for k in range(n):
        a = math.radians(start + k * 360 / n)
        yield k, 8 + r * math.cos(a), 8 + r * math.sin(a), math.degrees(a)


# ------------------------------------------------------------------ 화염
def fire():
    c = W('fire_crown', [Mat('iron', 'metal', '#3a3236'), Mat('ember', 'glow', '#ff6a1a', glow=True),
                          Mat('flame', 'glow', '#ffc23a', glow=True), Mat('core', 'glow', '#fff2b0', glow=True),
                          Mat('horn', 'stone', '#2a2224')])
    band(c, 'iron')
    for k, x, z, a in around(8, 5.0, 22.5):
        h = 4.6 if k % 2 == 0 else 3.0
        c.cbox((x, 7.6 + h / 2, z), (1.4, h, 1.4), 'ember')
        c.cbox((x, 7.6 + h + .6, z), (.8, 1.4, .8), 'flame')
    for s in (-1, 1):   # 옆으로 휘어 오르는 뿔
        c.seg((8 + s * 5.4, 7.2, 8), (8 + s * 8.6, 9.4, 8), 1.8, 1.8, 'horn', extend=.3)
        c.seg((8 + s * 8.4, 9.2, 8), (8 + s * 9.6, 13.2, 8), 1.2, 1.2, 'horn', extend=.3)
        c.seg((8 + s * 9.5, 13.0, 8), (8 + s * 9.2, 14.8, 8), .7, .7, 'ember', extend=.1)
    c.cbox((8, 7.0, 3.3), (1.8, 1.8, .6), 'core')
    c.cbox((8, 7.0, 12.7), (1.8, 1.8, .6), 'core')
    for p in ((5, 16, 8), (11.5, 15, 7), (8, 17.5, 9.5)):
        c.cbox(p, (.6, .6, .6), 'flame')

    r = W('fire_ring', [Mat('ember', 'glow', '#ff6a1a', glow=True), Mat('flame', 'glow', '#ffc23a', glow=True),
                        Mat('ash', 'stone', '#3a2e2c')])
    for k, x, z, a in around(16, 10.0):
        r.cbox((x, 8.2, z), (2.6, .5, 1.2), 'ash', ('y', -a + 90))
        if k % 2 == 0:
            r.cbox((x, 9.4, z), (.9, 2.0 + (k % 4) * .6, .9), 'ember')
            r.cbox((x, 10.8 + (k % 4) * .6, z), (.5, .8, .5), 'flame')
    return c, r


# ------------------------------------------------------------------ 서리
def frost():
    c = W('frost_crown', [Mat('silver', 'metal', '#c8d4e2'), Mat('ice', 'crystal', '#8fd8ff'),
                           Mat('deep', 'crystal', '#3d84c8'), Mat('rime', 'glow', '#e6fbff', glow=True)])
    band(c, 'silver')
    heights = [7.0, 3.6, 5.0, 3.0, 6.0, 3.4, 4.6, 3.2]
    for k, x, z, a in around(8, 4.9):
        h = heights[k]
        c.cbox((x, 7.6 + h / 2, z), (1.3 + h * .08, h, 1.3), 'ice' if k % 2 == 0 else 'deep')
        c.cbox((x, 7.6 + h + .4, z), (.6, .8, .6), 'rime')
    # 눈꽃 보석
    for zz in (3.2, 12.8):
        c.cbox((8, 7.0, zz), (2.4, .5, .5), 'rime')
        c.cbox((8, 7.0, zz), (.5, 2.4, .5), 'rime')
        c.cbox((8, 7.0, zz), (2.0, .5, .5), 'rime', ('z', 45))
        c.cbox((8, 7.0, zz), (2.0, .5, .5), 'rime', ('z', -45))
    r = W('frost_ring', [Mat('ice', 'crystal', '#8fd8ff'), Mat('deep', 'crystal', '#3d84c8'),
                         Mat('rime', 'glow', '#e6fbff', glow=True)])
    for k, x, z, a in around(12, 10.0):
        h = 1.6 + (k % 3) * 1.2
        r.cbox((x, 8 + h / 2, z), (1.4, h, 1.4), 'ice' if k % 2 else 'deep', ('y', a))
        r.cbox((x, 8 + h + .3, z), (.6, .6, .6), 'rime')
    for k, x, z, a in around(24, 10.0, 7.5):
        r.cbox((x, 8.1, z), (2.8, .3, .9), 'rime', ('y', -a + 90))
    return c, r


# ------------------------------------------------------------------ 가시
def thorns():
    c = W('thorns_crown', [Mat('vine', 'wood', '#3d5a24'), Mat('bark', 'wood', '#4a3020'),
                            Mat('spike', 'metal', '#e8dcc0'), Mat('berry', 'glow', '#ff3a4a', glow=True)])
    band(c, 'vine', h=2.2)
    for k, x, z, a in around(10, 4.9, 18):
        c.cbox((x, 7.0 + (k % 2), z), (1.6, 1.0, 1.6), 'bark', ('y', a + 30))
        # 바깥·위로 뻗는 가시
        ox, oz = x + (x - 8) * .45, z + (z - 8) * .45
        c.seg((x, 8.4, z), (ox, 11.8 + (k % 3), oz), .8, .8, 'spike', extend=.1)
    for k, x, z, a in around(5, 4.9, 0):
        c.cbox((x, 9.0, z), (1.0, 1.0, 1.0), 'berry')
    r = W('thorns_ring', [Mat('vine', 'wood', '#3d5a24'), Mat('spike', 'metal', '#e8dcc0'),
                          Mat('berry', 'glow', '#ff3a4a', glow=True)])
    for k, x, z, a in around(18, 10.0):
        r.cbox((x, 8.4, z), (2.4, .8, .8), 'vine', ('y', -a + 90 + (k % 2) * 25))
        if k % 2 == 0:
            ox, oz = x + (x - 8) * .2, z + (z - 8) * .2
            r.seg((x, 8.6, z), (ox, 11.0, oz), .6, .6, 'spike', extend=.1)
        if k % 6 == 3:
            r.cbox((x, 9.2, z), (.8, .8, .8), 'berry')
    return c, r


# ------------------------------------------------------------------ 흡혈
def vampire():
    c = W('vampire_crown', [Mat('black', 'metal', '#221a22'), Mat('crimson', 'metal', '#8a1426'),
                             Mat('ruby', 'glow', '#ff2a4a', glow=True), Mat('wing', 'flat', '#3a1830'),
                             Mat('bone', 'metal', '#ece0d0')])
    band(c, 'black')
    for k, x, z, a in around(6, 4.9, 30):
        c.cbox((x, 9.2, z), (1.2, 3.2, 1.2), 'crimson')
        c.cbox((x, 11.2, z), (.6, 1.0, .6), 'ruby')
    c.cbox((8, 7.4, 3.0), (2.2, 2.6, .8), 'ruby')
    c.cbox((8, 9.6, 3.0), (1.0, 1.4, .8), 'black')
    for s in (-1, 1):   # 박쥐 날개 (뼈 + 피막)
        c.seg((8 + s * 5.2, 8.2, 8), (8 + s * 9.0, 11.6, 8), .8, .8, 'bone', extend=.2)
        c.seg((8 + s * 9.0, 11.6, 8), (8 + s * 12.6, 10.6, 8), .6, .6, 'bone', extend=.2)
        for (p, q) in (((5.6, 8.0), (9.2, 11.0)), ((7.0, 8.0), (11.0, 10.2)), ((8.4, 8.4), (12.0, 9.8))):
            c.seg((8 + s * p[0], p[1], 8), (8 + s * q[0], q[1], 8), 1.8, .3, 'wing', extend=.2)
        c.seg((8 + s * 8.0, 7.6, 8), (8 + s * 12.0, 8.6, 8), 1.6, .3, 'wing', extend=.2)
    r = W('vampire_ring', [Mat('crimson', 'metal', '#6a1020'), Mat('blood', 'glow', '#ff2a4a', glow=True),
                           Mat('black', 'metal', '#221a22')])
    for k, x, z, a in around(20, 10.0):
        r.cbox((x, 8.2, z), (2.4, .4, .9), 'crimson' if k % 2 else 'black', ('y', -a + 90))
    for k, x, z, a in around(5, 10.0, 18):
        r.cbox((x, 8.8, z), (1.6, .6, 1.6), 'blood', ('y', a + 45))
        r.cbox((x, 9.8, z), (.6, 1.4, .6), 'blood')
    return c, r


# ------------------------------------------------------------------ 질주
def swift():
    c = W('swift_crown', [Mat('gold', 'metal', '#e8b93a'), Mat('teal', 'metal', '#2aa89a'),
                           Mat('bolt', 'glow', '#fff27a', glow=True), Mat('feather', 'flat', '#e8f4f0'),
                           Mat('feather2', 'flat', '#7fd8c8')])
    band(c, 'gold')
    for k, x, z, a in around(4, 5.0, 45):   # 번개 꼬챙이
        c.seg((x, 7.6, z), (x + .8, 10.0, z), .9, .9, 'bolt', extend=.1)
        c.seg((x + .8, 10.0, z), (x - .4, 11.4, z), .8, .8, 'bolt', extend=.1)
        c.seg((x - .4, 11.4, z), (x + .6, 13.6, z), .6, .6, 'bolt', extend=.1)
    c.cbox((8, 7.0, 3.2), (1.8, 1.8, .6), 'teal')
    for s in (-1, 1):   # 뒤로 젖힌 깃털 날개
        for i, (ln, ang, mat) in enumerate(((6.0, 25, 'feather'), (5.0, 40, 'feather2'), (4.0, 55, 'feather'))):
            bx, by = 8 + s * 5.0, 7.4 + i * .5
            ex = bx + s * ln * math.cos(math.radians(ang))
            ey = by + ln * math.sin(math.radians(ang))
            c.seg((bx, by, 9.2 + i * .6), (ex, ey, 10.4 + i * .6), 1.4 - i * .2, .4, mat, extend=.2)
    r = W('swift_ring', [Mat('wind', 'glow', '#bff6ee', glow=True), Mat('teal', 'metal', '#2aa89a'),
                         Mat('bolt', 'glow', '#fff27a', glow=True)])
    for k in range(3):   # 소용돌이 바람 세 갈래
        for i in range(9):
            a = math.radians(k * 120 + i * 12)
            rr = 10.0 - i * .25
            r.cbox((8 + rr * math.cos(a), 8.3 + i * .15, 8 + rr * math.sin(a)), (2.4 - i * .18, .4, .6), 'wind',
                   ('y', -math.degrees(a) + 90))
    for k, x, z, a in around(6, 10.0, 60):
        r.cbox((x, 8.2, z), (1.2, .4, 1.2), 'teal')
    return c, r


if __name__ == '__main__':
    for fn in (fire, frost, thorns, vampire, swift):
        for w in fn():
            export(w)
            print('ok', w.name, len(w.boxes))
