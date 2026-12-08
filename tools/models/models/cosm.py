"""착용 꾸미기 24종 (머리·얼굴·등·허리). 플레이어 몸 기준 좌표: 발 y=0, 몸통 x -4~4·y 12~24·z -2~2, 머리 x -4~4·y 24~32·z -4~4, 앞이 -z.
모자 겉옷 층(머리 +0.5)과 겹치지 않게 머리 꾸미기는 4.5 바깥에 붙임. 파일마다 make('<id>') 로 하나씩 만듦."""
import math

from kit import plain, plate, glow, cloth, bone, wood, fur, rock, seams, trim, R
from paint import pick, form, tex_jitter
from vox import Model

GOLD = '#d8b050'
H = 'head'


def crown_band(m, b, mat, y=31.5, h=2):
    for x, z, w, d in ((-5, -5, 10, 0.5), (-5, 4.5, 10, 0.5), (-5, -4.5, 0.5, 9), (4.5, -4.5, 0.5, 9)):
        m.box(b, (x, y, z), (w, h, d), mat)


def ash_crown(m):
    b = m.bone('crown', pivot=(0, 32, 0))
    crown_band(m, b, plate(GOLD, 1, rivet=False))
    for x in (-4.5, -0.5, 3.5):
        m.box(b, (x, 33.5, -5), (1, 2 if x != -0.5 else 3, 0.5), plate(GOLD, 2, rivet=False))
        m.box(b, (x, 33.5, 4.5), (1, 2, 0.5), plate(GOLD, 3, rivet=False))
    for x, z in ((-1, -5.3), (-3.5, -5.3), (2.5, -5.3)):
        m.box(b, (x, 32, z), (1, 1, 0.5), glow('#ff8a3a'))
    m.box(b, (-0.5, 36.5, -5), (1, 1, 0.5), glow('#ffc060'))


def deepslate_horns(m):
    b = m.bone('helm', pivot=(0, 30, 0))
    m.box(b, (-5, 29.5, -5), (10, 3, 10), rock('#4a4a55', 1, 2.5))
    m.box(b, (-5, 32.5, -4.5), (10, 1, 9), rock('#4a4a55', 2, 2.5, 0.2))
    m.box(b, (-5.5, 28.5, -5.5), (11, 1.5, 1), rock('#3a3a44', 3, 2.0))
    # 왼쪽 긴 뼈 뿔 (말려 올라감)
    for i, (x, y, z, w) in enumerate(((5, 31, -1, 3), (7.5, 32.5, -0.5, 2.5), (9.5, 34.5, 0, 2), (10.5, 37, 0.5, 1.5), (10, 39, 1, 1))):
        m.box(b, (x, y, z), (w, w, w), bone('#d8ccb0', 4 + i))
    # 오른쪽 부러진 뿔
    m.box(b, (-8, 31, -1), (3, 3, 3), bone('#d8ccb0', 9))
    m.box(b, (-9.5, 32, -0.5), (2, 2, 2), bone('#b8ac90', 10))


def sculk_eclipse(m):
    b = m.bone('crown', pivot=(0, 32, 0))
    crown_band(m, b, plain('#1e2a3a'))
    for x in (-4.5, 3.5):
        m.box(b, (x, 33.5, -5), (1, 3, 0.5), plain('#1e2a3a', 0.3))
    m.box(b, (-1, 33, -5.3), (2, 2, 0.5), glow('#2bd9c9'))
    o = m.bone('orbit', b, pivot=(0, 34, 0))
    for i in range(8):
        a = i * math.pi / 4
        m.box(o, (math.cos(a) * 6 - 0.5, 35 + (i % 2) * 0.5, math.sin(a) * 6 - 0.5), (1, 1, 1), glow('#2bd9c9', 0.2) if i % 2 else plain('#1e2a3a'))


def cat_ears(m):
    b = m.bone('ears', pivot=(0, 32, 0))
    for side in (-1, 1):
        x = side * 3 - 1.5
        m.box(b, (x, 32, -1), (3, 1.5, 1.5), fur('#f2d7b6', 1))
        m.box(b, (x + 0.5, 33.5, -1), (2, 1, 1.5), fur('#f2d7b6', 2))
        m.box(b, (x + 1, 34.5, -1), (1, 1, 1.5), fur('#f2d7b6', 3))
        m.box(b, (x + 0.75, 32.5, -1.3), (1.5, 1.5, 0.5), plain('#f0a8b0'))


def flower_crown(m):
    b = m.bone('crown', pivot=(0, 32, 0))
    crown_band(m, b, plain('#5a8a3a', 0, j=0.4), y=31, h=1.5)
    cols = ['#f0d040', '#e8705a', '#f4f0e8', '#f0d040', '#e8705a', '#9ad070']
    spots = [(-4, -5.3), (-1, -5.3), (2, -5.3), (5, -2), (5, 2), (-5.5, 1), (-5.5, -2.5), (0, 5), (3, 5)]
    for i, (x, z) in enumerate(spots):
        w, d = (1.5, 0.6) if abs(z) > 5 else (0.6, 1.5)
        m.box(b, (x - (0 if abs(z) > 5 else 0.3), 31.5, z), (w, 1.5, d), plain(cols[i % len(cols)], 0.4))


def frog_hood(m):
    b = m.bone('hood', pivot=(0, 30, 0))
    g = plain('#8bd450', 0, j=0.3)
    m.box(b, (-5, 32, -5), (10, 1.5, 10), g)
    m.box(b, (-5, 24, -4.5), (0.5, 8, 9.5), g)
    m.box(b, (4.5, 24, -4.5), (0.5, 8, 9.5), g)
    m.box(b, (-5, 24, 4.5), (10, 8, 0.5), g)
    m.box(b, (-5, 31, -5), (10, 1, 0.5), plain('#f0e8c8'))
    for side in (-1, 1):
        x = side * 2.5 - 1.5
        m.box(b, (x, 33.5, -4), (3, 2.5, 3), g)
        m.box(b, (x + 0.5, 34.5, -4.3), (2, 1.5, 0.5), plain('#f8f8f0', 0.5))
        m.box(b, (x + 1, 34.5, -4.5), (1, 1, 0.5), plain('#2a2228'))
    m.box(b, (-1.5, 33.5, 0.5), (3, 0.5, 3), plain('#4a8a3a', 0.2))
    m.box(b, (-0.5, 34, 1.5), (1, 1, 1), plain('#f0a0c0', 0.3))


def sculk_eyepatch(m):
    b = m.bone('patch', pivot=(0, 28, 0))
    m.box(b, (-3.5, 26, -4.7), (3, 3, 0.5), trim(plain('#1e2a3a'), '#2bd9c9'))
    m.box(b, (-2.5, 27, -4.9), (1, 1, 0.5), glow('#2bd9c9', -0.2))
    for x, z, w, d in ((-4.6, -4.6, 9.2, 0.3), (-4.6, 4.3, 9.2, 0.3), (-4.6, -4.6, 0.3, 9.2), (4.3, -4.6, 0.3, 9.2)):
        m.box(b, (x, 28, z), (w, 0.5, d), plain('#1e2a3a', -0.3))
    m.box(b, (-4.9, 26.5, 1), (0.5, 1.5, 0.5), plain('#1e2a3a'))


def wolf_mask(m):
    b = m.bone('mask', pivot=(0, 26, 0))
    m.box(b, (-4.5, 24, -5), (9, 3, 0.5), bone('#e0d6c0', 1))
    m.box(b, (-1.5, 25.5, -6), (3, 2, 1), bone('#e0d6c0', 2))
    m.box(b, (-1, 27, -6.2), (2, 0.5, 0.5), plain('#2a2228'))
    for x in (-2.5, 1.5):
        m.box(b, (x, 23, -5.2), (1, 1.5, 0.5), bone('#f0ece0', 3))
    for i in range(3):
        m.box(b, (2 + i * 0.8, 24.5 + i * 0.5, -5.3), (0.5, 2, 0.5), plain('#b3261e', 0.2))
    m.box(b, (-4, 25.5, -5.3), (2, 0.5, 0.5), plain('#b3261e', 0.2))
    for x in (-4.6, 4.1):
        m.box(b, (x, 26, -4.6), (0.5, 0.5, 9.2), plain('#5a3a2a'))


def ender_eyes(m):
    m.glow_exempt = True
    b = m.bone('eyes', pivot=(0, 28, 0))
    for x in (-3, 1):
        m.box(b, (x, 27, -4.6), (2, 1, 0.5), glow('#b57bff'))
        m.box(b, (x + (1 if x > 0 else 0), 27.5, -4.7), (1, 0.5, 0.5), glow('#f0e8ff'))


def peach_blush(m):
    b = m.bone('blush', pivot=(0, 26, 0))
    for x in (-4, 2):
        m.box(b, (x, 26, -4.6), (2, 1, 0.5), plain('#ffb3a7', 0.3))


def star_monocle(m):
    b = m.bone('monocle', pivot=(0, 28, 0))
    ring = plate('#ffe680', 1, rivet=False)
    for x, y, w, h in ((0.5, 29, 4, 0.5), (0.5, 25.5, 4, 0.5), (0.5, 26, 0.5, 3), (4, 26, 0.5, 3)):
        m.box(b, (x, y, -5), (w, h, 0.5), ring)
    m.box(b, (1, 26, -4.8), (3, 3, 0.3), plain('#e8f4ff', 0.8))
    m.box(b, (4.5, 22, -4.8), (0.5, 4, 0.5), ring)
    m.box(b, (4, 29.5, -5.1), (1, 1, 0.5), glow('#fff4a0'))


def brass_glasses(m):
    b = m.bone('glasses', pivot=(0, 28, 0))
    br = plate('#b08d57', 1, rivet=False)
    for x0 in (-4, 0.5):
        for x, y, w, h in ((x0, 28.5, 3.5, 0.5), (x0, 25.5, 3.5, 0.5), (x0, 26, 0.5, 2.5), (x0 + 3, 26, 0.5, 2.5)):
            m.box(b, (x, y, -5), (w, h, 0.5), br)
        m.box(b, (x0 + 0.5, 26, -4.8), (2.5, 2.5, 0.3), plain('#d8ecf0', 0.6))
    m.box(b, (-0.5, 27.5, -5), (1, 0.5, 0.5), br)
    for x in (-4.6, 4.1):
        m.box(b, (x, 27.5, -4.6), (0.5, 0.5, 6), br)


def wings(m, mat_bone, mat_mem, mat_tip, span=12, tip=9, y=21, chord=9):
    """등 날개: 위 뼈대 + 아래로 갈수록 짧아지는 깃 줄. 이름이 wing_ 이 아니라 날갯짓 없이 고정 (펼친 모양 그대로)."""
    total = span + tip
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'wingc_{s}', pivot=(side * 1.5, y, 2.5), rot=(0, -25 * side, 18 * side))
        m.box(w, (1.5 if side > 0 else -1.5 - total, y, 2.5), (total, 2, 1), mat_bone)
        rows = max(2, chord // 2)
        for k in range(rows):
            ln = total - k * (total * 0.8 / rows)
            m.box(w, (1.5 if side > 0 else -1.5 - ln, y - 2 - 2 * k, 2.75), (ln, 2, 1), mat_mem if k % 2 == 0 else mat_tip)


def lava_wings(m):
    lava = '#ff6a1a'
    wings(m, rock('#34303a', 1, 2.0), seams(rock('#3a2a2a', 2, 2.5, -0.3), lava, 3, 0.3, 2.5), seams(rock('#3a2a2a', 4, 2.5, -0.3), lava, 5, 0.3, 2.5))


def dawn_wings(m):
    def feather(seed):
        r = R('#e8f4fc')
        return lambda t: (pick(r, form(t, 0.6, 0.5, 0.3) + tex_jitter(t, seed, 0.2) + (0.6 if t.fy % 3 == 0 else -0.2) - (0.9 if t.fy == t.fh - 1 and t.fx % 2 else 0)), False)
    wings(m, plain('#bce7fd', 0.3), feather(1), feather(2), span=11, tip=10, chord=10)


def glass_butterfly(m):
    def wing_mat(seed):
        r = R('#ffc8e8')
        def mt(t):
            if (t.fx + t.fy) % 5 == 0 or t.fx in (0, t.fw - 1) or t.fy in (0, t.fh - 1):
                return pick(R('#8a5a8a'), 0.2), False
            return pick(r, form(t, 0.4, 0.4, 0.2) + tex_jitter(t, seed, 0.3) + 0.5), False
        return mt
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'wing_{s}', pivot=(side * 1, 20, 2.5), rot=(0, -25 * side, 0))
        x0 = 1 if side > 0 else -9
        m.box(w, (x0, 18, 2.5), (8, 8, 0.5), wing_mat(1 + side))
        m.box(w, (x0 + (0 if side > 0 else 2), 13, 2.5), (6, 5, 0.5), wing_mat(3 + side))
        m.box(w, (x0 + (7 if side > 0 else 0), 25, 2.4), (1, 1, 0.5), glow('#fff0f8', 0))


def twin_blades(m):
    b = m.bone('blades', pivot=(0, 18, 2.5))
    for side in (-1, 1):
        s = m.bone(f'blade_{"l" if side > 0 else "r"}', b, pivot=(0, 18, 2.5), rot=(0, 0, 35 * side))
        m.box(s, (-0.5, 9, 2.6), (1, 16, 0.5), plate('#9aa0aa', 1 + side, rivet=False))
        m.box(s, (-0.25, 9, 2.4), (0.5, 15, 0.3), plain('#d8dce4', 0.6))
        m.box(s, (-2, 25, 2.5), (4, 1, 1), plate('#2b2b33', 3, rivet=False))
        m.box(s, (-0.5, 26, 2.5), (1, 3, 1), plain('#3a2a20'))
    m.box(b, (-4.5, 17, 2.1), (9, 1, 0.5), plain('#3a2a20'))


def storm_cape(m):
    c = m.bone('cape', pivot=(0, 24, 2.2))
    m.box(c, (-5, 4, 2.2), (10, 20, 1), trim(cloth('#1f2a5a', 1, ragged=True), '#cfe8ff', top=False))
    m.box(c, (-5.5, 22.5, 1.5), (11, 1.5, 1.5), plain('#c8a050', 0.2))
    for y, x in ((18, -2), (14, 1), (10, -1)):
        m.box(c, (x, y, 3.25), (2, 1, 0.2), glow('#cfe8ff', -0.2))


def bear_backpack(m):
    b = m.bone('pack', pivot=(0, 18, 2))
    m.box(b, (-3.5, 13, 2), (7, 9, 4), fur('#c8873a', 1))
    m.box(b, (-2, 14, 6), (4, 3, 1), fur('#e8c890', 2))
    m.box(b, (-0.5, 16.5, 6.5), (1, 0.5, 0.5), plain('#2a1e1a'))
    m.box(b, (-2.5, 18, 6), (1, 1, 0.3), plain('#2a1e1a'))
    m.box(b, (1.5, 18, 6), (1, 1, 0.3), plain('#2a1e1a'))
    for x in (-3.5, 1.5):
        m.box(b, (x, 22, 3), (2, 2, 2), fur('#c8873a', 3))
    for x in (-3, 2):
        m.box(b, (x, 12, -2.3), (1, 12, 0.3), plain('#5a3a2a'))
        m.box(b, (x, 23.5, -2.3), (1, 0.5, 4.5), plain('#5a3a2a'))


def belt(m, b, c='#6b4a2f', y=12):
    for x, z, w, d in ((-4.5, -2.5, 9, 0.5), (-4.5, 2, 9, 0.5), (-4.5, -2, 0.5, 4), (4, -2, 0.5, 4)):
        m.box(b, (x, y, z), (w, 1.5, d), plain(c))
    m.box(b, (-1, y - 0.25, -2.75), (2, 2, 0.5), plate('#c8a050', 1, rivet=False))


def rusty_chains(m):
    b = m.bone('chains', pivot=(0, 12, 0))
    rust = plate('#8a5a3a', 2, rivet=False)
    for i in range(9):
        x = -4.5 + i
        m.box(b, (x, 12 - (0.5 if i % 2 else 0), -2.7), (1, 1, 0.5), rust)
        m.box(b, (x, 12 - (0.5 if i % 2 == 0 else 0), 2.2), (1, 1, 0.5), rust)
    for i in range(4):
        m.box(b, (4.3, 11 - i * 1.2, -0.5 + (i % 2) * 0.5), (0.5, 1, 1), rust)


def soul_lantern(m):
    b = m.bone('belt', pivot=(0, 12, 0))
    belt(m, b)
    lan = m.bone('lantern', b, pivot=(4.5, 12, 0))
    m.box(lan, (4.5, 10, -0.25), (0.5, 2, 0.5), plain('#3a3a40'))
    m.box(lan, (3.75, 6.5, -1), (2, 3.5, 2), plate('#3a3a40', 3, rivet=False))
    m.box(lan, (4, 7, -1.2), (1.5, 2.5, 2.4), glow('#6fe3e0'))


def quiver_belt(m):
    b = m.bone('belt', pivot=(0, 12, 0))
    belt(m, b, '#8b5a2b')
    q = m.bone('quiver', b, pivot=(0, 18, 2.5), rot=(0, 0, 25))
    m.box(q, (-1.5, 11, 2.5), (3, 11, 3), trim(plain('#8b5a2b'), '#c8a050'))
    for x, z in ((-1, 3), (0, 4), (0.5, 3)):
        m.box(q, (x, 22, z), (0.5, 3, 0.5), wood('#d8c8a0', 4))
        m.box(q, (x - 0.25, 25, z - 0.25), (1, 1.5, 1), plain('#f0f0f0'))


def tail(m, cols, segs, up):
    prev, z, y = None, 2, 12.5
    for i, (w, ln) in enumerate(segs):
        prev = m.bone(f'tail{i}', prev, pivot=(0, y, z), rot=(up[i], 0, 0))
        m.box(prev, (-w / 2, y - w / 2, z), (w, w, ln), fur(cols[i], 1 + i))
        z += ln


def fox_tail(m):
    tail(m, ['#ff8a3d', '#ff8a3d', '#ff9a50', '#f4ecdc'], [(2, 2), (3, 3), (3.5, 3), (2.5, 2)], [-10, -15, -10, -5])


def cat_tail(m):
    tail(m, ['#1a1a1a'] * 5, [(1.5, 3), (1.5, 3), (1.5, 3), (1.5, 2), (1.5, 2)], [20, -25, -30, -30, -20])


def pixel_balloon(m):
    b = m.bone('balloon', pivot=(0, 12, 2.5))
    m.box(b, (-0.25, 12, 2.5), (0.5, 24, 0.5), plain('#f0f0f0', 0.4))
    hb = m.bone('lantern', b, pivot=(0, 36, 3))
    pink = plain('#ff6b9a', 0.2)
    for x, y, w, h in ((-3, 38, 2, 3), (1, 38, 2, 3), (-2.5, 36, 5, 2), (-1.5, 35, 3, 1), (-0.5, 34, 1, 1), (-3.5, 38, 7, 2)):
        m.box(hb, (x, y, 2), (w, h, 2), pink)
    m.box(hb, (-2.5, 40, 1.8), (1, 1, 0.5), plain('#ffd8e8', 0.8))


TABS = {'ash_crown': H, 'deepslate_horns': H, 'sculk_eclipse': H, 'cat_ears': H, 'flower_crown': H, 'frog_hood': H,
        'sculk_eyepatch': H, 'wolf_mask': H, 'ender_eyes': H, 'peach_blush': H, 'star_monocle': H, 'brass_glasses': H}


def make(name):
    m = Model(name, 'cosmetics', seed=sum(map(ord, name)) % 97, attach=TABS.get(name, 'body'))
    box = m.box
    # 텍스처 칸은 정수: 얇은 판(0.5)은 1칸으로
    m.box = lambda b, frm, size, mat: box(b, frm, tuple(max(1, round(v)) for v in size), mat)
    globals()[name](m)
    return m
