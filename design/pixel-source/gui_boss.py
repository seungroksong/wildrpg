"""보스 체력바 테마 (bossbar_themes.png 256x256) + 보스 엠블럼 (boss_emblems.png 128x32)."""
from gui_lib import *

BAR_W = 182
BOSSBAR = {
    'frames': {
        'moss': [0, 0, 200, 24], 'frost': [0, 24, 200, 24], 'basalt': [0, 48, 200, 24], 'end': [0, 72, 200, 24],
        'common': [0, 96, 224, 26], 'twin': [0, 122, 212, 24],
    },
    'bar_offset': {'moss': [9, 10], 'frost': [9, 10], 'basalt': [9, 10], 'end': [9, 10], 'common': [33, 11],
                   'twin_left': [9, 10], 'twin_right': [113, 10]},
    'twin_half_width': 90,
    'emblem_socket_common': [3, 5, 16, 16],
    'fills': {'moss': [0, 150, 182, 5], 'frost': [0, 156, 182, 5], 'basalt': [0, 162, 182, 5], 'end': [0, 168, 182, 5],
              'common_tintable': [0, 174, 182, 5], 'delay_white': [0, 180, 182, 5], 'empty': [0, 186, 182, 5],
              'twin_nebula': [0, 192, 182, 5], 'twin_eclipse': [0, 198, 182, 5]},
    'phase_tick': [0, 206, 3, 9], 'awaken_marker': [4, 206, 7, 11],
}
EMBLEMS = {
    'size': 16,
    'row0': ['cauldron_witch', 'sand_pharaoh', 'prismarine_abyss', 'lantern_wraith', 'storm_colossus', 'skeleton_lord', 'blood_moon_hunter', 'nebula_eclipse_twins'],
    'row1': ['moss_colossus', 'frost_sorcerer', 'basalt_scorpion', 'end_rift_knight', 'nebula_half', 'eclipse_half', 'boss_hunter', 'generic'],
}
THEME = {
    'moss': (STONEG, MOSSG), 'frost': (R('1a2238', '2b3754', '415173', '5d7093', '8399b7', 'b3c5dc', 'e2ecf7'), ICEG),
    'basalt': (BASALTG, LAVAG), 'end': (R('07040d', '120a1d', '1e1230', '2c1b45', '3e2860', '573a80'), AMETHG),
}


def plate(c, x, y, w, h, ramp, bar_x, bar_y, bar_w):
    m = m_rect(c.w, c.h, (x + 2, y + 6, x + w - 3, y + h - 5)) | m_rect(c.w, c.h, (x + 4, y + 5, x + w - 5, y + h - 4))
    shade(c, m, ramp[:6], bevel=1.5, grad=0.9, base=0.5)
    outline(c, m, (2, 2, 4, 255))
    inset(c, bar_x - 1, bar_y - 1, bar_w + 2, 7, (6, 6, 8, 255), (0, 0, 0, 255), ramp[4])
    return m


def frame(c, theme, x, y):
    base, acc = THEME[theme]
    plate(c, x, y, 200, 24, base, x + 9, y + 10, BAR_W)
    if theme == 'moss':
        for k in range(x + 4, x + 196):
            if (k * 13) % 7 < 4:
                c.px(k, y + 5, acc[3]); c.px(k, y + 6, acc[4] if k % 3 else acc[5])
            if (k * 11) % 9 < 2:
                c.vline(k, y + 17, y + 18 + (k % 3), acc[3])
        for ex in (x + 1, x + 192):
            leaf = m_poly(c.w, c.h, [(ex, y + 12), (ex + 4, y + 4), (ex + 7, y + 12), (ex + 4, y + 20)])
            shade(c, leaf, acc[1:], bevel=1, grad=1, base=0.55)
            c.vline(ex + 4, y + 6, y + 18, acc[2])
            outline(c, leaf, acc[0])
        c.px(x + 60, y + 4, (240, 140, 180, 255)); c.px(x + 140, y + 4, (250, 230, 120, 255))
    elif theme == 'frost':
        for ex in (x + 5, x + 194):
            for dx, len_ in ((-3, 5), (0, 8), (3, 4)):
                sp = m_poly(c.w, c.h, [(ex + dx - 2, y + 8), (ex + dx, y + 8 - len_), (ex + dx + 2, y + 8)])
                shade(c, sp, acc[1:], bevel=0, grad=1, base=0.6)
                outline(c, sp, acc[0], only_outside_canvas_empty=True)
        for cx in (x + 100,):
            cr = m_poly(c.w, c.h, [(cx - 5, y + 6), (cx, y - 1), (cx + 5, y + 6)])
            shade(c, cr, acc[1:], bevel=1, grad=1, base=0.65)
            outline(c, cr, acc[0])
        for k in range(x + 6, x + 194, 7):
            c.px(k, y + 6, acc[5])
    elif theme == 'basalt':
        r = rng(7)
        for _ in range(14):
            k = int(r.integers(x + 6, x + 194))
            c.pts([(k, y + 6), (k + 1, y + 7), (k + 1, y + 8)], acc[3])
            c.px(k, y + 6, acc[4])
        for k in range(x + 8, x + 192, 9):
            c.px(k, y + 17, acc[2])
        for ex in (x + 2, x + 193):
            sp = m_poly(c.w, c.h, [(ex, y + 6), (ex + 2, y), (ex + 5, y + 6)])
            shade(c, sp, base[1:], bevel=0, grad=1, base=0.5)
            c.px(ex + 2, y + 2, acc[4])
    else:  # end
        for ex in (x - 1, x + 192):
            cr = m_poly(c.w, c.h, [(ex + 4, y + 2), (ex + 8, y + 12), (ex + 4, y + 22), (ex, y + 12)])
            shade(c, cr, acc[1:], bevel=1, grad=1, base=0.6)
            outline(c, cr, acc[0])
            c.px(ex + 4, y + 8, (255, 230, 255, 255))
        for k in range(x + 12, x + 190, 12):
            c.px(k, y + 6, acc[5]); c.px(k + 1, y + 6, acc[3])


def common_frame(c, x, y):
    base = IRONG
    plate(c, x + 14, y, 210, 26, R('0c0c12', '17171f', '24242f', '35353f', '4a4a55', '62626c'), x + 33, y + 11, BAR_W)
    # 엠블럼 받침 원
    sock = m_circle(c.w, c.h, x + 11, y + 13, 12)
    shade(c, sock, BRASS[1:], bevel=2, grad=1, base=0.55)
    c.fill(m_circle(c.w, c.h, x + 11, y + 13, 9.4), (8, 8, 12, 255))
    outline(c, sock, (2, 2, 4, 255))
    for k in range(x + 40, x + 214, 16):
        c.px(k, y + 6, BRASS[4])
        c.px(k, y + 19, BRASS[2])
    c.pts([(x + 222, y + 12), (x + 222, y + 13), (x + 221, y + 12)], BRASS[4])


def twin_frame(c, x, y):
    NEB = R('2a2f3e', '4a5266', '6f7a92', '98a3ba', 'c4cddd', 'eef2f8')
    ECL = R('050308', '0d0814', '160d22', '221333', '301b47', '442560')
    plate(c, x, y, 106, 24, NEB, x + 9, y + 10, 90)
    plate(c, x + 106, y, 106, 24, ECL, x + 113, y + 10, 90)
    # 가운데 해/달 장식
    cx, cy = x + 106, y + 12
    orb = m_circle(c.w, c.h, cx, cy, 9)
    shade(c, orb, BRASS[1:], bevel=1.5, grad=1, base=0.55)
    left = m_circle(c.w, c.h, cx, cy, 6.5) & m_rect(c.w, c.h, (0, 0, cx - 1, c.h - 1))
    right = m_circle(c.w, c.h, cx, cy, 6.5) & ~left
    shade(c, left, NEB[1:], bevel=0, grad=1, base=0.7)
    c.fill(right, (4, 2, 8, 255))
    c.fill(edge_in(right) & m_rect(c.w, c.h, (cx + 1, 0, c.w - 1, c.h - 1)), AMETHG[4])
    outline(c, orb, (2, 2, 4, 255))


def fill_strip(c, x, y, ramp, w=BAR_W, segments=True):
    rows = [ramp[-1], ramp[-2], ramp[-3], ramp[-3], ramp[-4]]
    for i, col in enumerate(rows):
        c.hline(x, x + w - 1, y + i, col)
    if segments:
        for k in range(x + 9, x + w, 10):
            c.vline(k, y + 1, y + 3, (*ramp[-4][:3], 255))


def bossbar_themes():
    c = Cv(256, 256)
    for t in ('moss', 'frost', 'basalt', 'end'):
        x, y, _, _ = BOSSBAR['frames'][t]
        frame(c, t, x, y)
    common_frame(c, *BOSSBAR['frames']['common'][:2])
    twin_frame(c, *BOSSBAR['frames']['twin'][:2])
    F = BOSSBAR['fills']
    fill_strip(c, *F['moss'][:2], MOSSG)
    fill_strip(c, *F['frost'][:2], ICEG)
    fill_strip(c, *F['basalt'][:2], LAVAG)
    fill_strip(c, *F['end'][:2], AMETHG)
    fill_strip(c, *F['common_tintable'][:2], R('606060', '8a8a8a', 'b0b0b0', 'd8d8d8', 'ffffff'))
    x, y = F['delay_white'][:2]
    c.rect(x, y, BAR_W, 5, (255, 255, 255, 230)); c.hline(x, x + BAR_W - 1, y + 4, (200, 200, 200, 230))
    x, y = F['empty'][:2]
    c.rect(x, y, BAR_W, 5, (14, 12, 16, 255)); c.hline(x, x + BAR_W - 1, y, (26, 22, 30, 255))
    fill_strip(c, *F['twin_nebula'][:2], R('4a5266', '6f7a92', '98a3ba', 'c4cddd', 'eef2f8', 'ffffff'))
    fill_strip(c, *F['twin_eclipse'][:2], R('160d22', '301b47', '461468', '6a2296', '9a45c8', 'd294f2'))
    x, y, w, h = BOSSBAR['phase_tick']
    c.vline(x + 1, y, y + h - 1, (255, 255, 255, 255)); c.vline(x, y, y + h - 1, (20, 20, 20, 255)); c.vline(x + 2, y, y + h - 1, (20, 20, 20, 255))
    x, y, w, h = BOSSBAR['awaken_marker']
    m = m_poly(256, 256, [(x + 3, y), (x + 6, y + 4), (x + 3, y + 10), (x, y + 4)])
    shade(c, m, REDG[1:], bevel=0, grad=1, base=0.6)
    outline(c, m, (10, 2, 2, 255), only_outside_canvas_empty=False)
    return c


# ---- 엠블럼 ---------------------------------------------------------------
def emb(kind):
    c = Cv(16, 16)
    if kind == 'cauldron_witch':
        pot = m_ell(16, 16, (2, 6, 13, 15)) & m_rect(16, 16, (0, 7, 15, 15))
        shade(c, pot, R('101014', '1e1e26', '30303c', '484858'), bevel=1, grad=1, base=0.5)
        c.hline(2, 13, 7, IRONG[4])
        for p, r in [((5, 5), 1.6), ((9, 3), 1.8), ((11, 6), 1.2)]:
            c.fill(m_circle(16, 16, p[0], p[1], r), (150, 240, 60, 255))
        c.px(9, 2, (220, 255, 160, 255))
    elif kind == 'sand_pharaoh':
        m = m_poly(16, 16, [(3, 2), (12, 2), (14, 10), (8, 15), (1, 10)])
        shade(c, m, BRASS[1:], bevel=1, grad=1, base=0.55)
        for x in range(3, 13, 2):
            c.vline(x, 3, 6, BRASS[2])
        c.pts([(5, 8), (6, 8), (9, 8), (10, 8)], TEALG[5])
        c.pts([(10, 10), (11, 11)], BRASS[1])
    elif kind == 'prismarine_abyss':
        m = m_circle(16, 16, 7.5, 7.5, 7)
        shade(c, m, R('0a2a2a', '145050', '1f7a72', '3aa898', '6cd0bc'), bevel=1, grad=1, base=0.5)
        c.fill(m_circle(16, 16, 7.5, 7.5, 3.6), (240, 230, 180, 255))
        c.fill(m_circle(16, 16, 7.5, 7.5, 1.6), (20, 10, 8, 255))
    elif kind == 'lantern_wraith':
        lantern_m = m_rect(16, 16, (4, 4, 11, 13))
        shade(c, lantern_m, R('0a4d52', '128a8a', '27c4bd', '6ef0e0', 'c9fff6'), bevel=0, grad=0.6, base=0.5, dome=1)
        for x in (4, 7, 8, 11):
            c.vline(x, 4, 13, IRONG[2])
        c.hline(3, 12, 3, IRONG[3]); c.hline(3, 12, 14, IRONG[3]); c.pts([(7, 1), (8, 1), (7, 2), (8, 2)], IRONG[4])
    elif kind == 'storm_colossus':
        m = m_poly(16, 16, [(9, 0), (3, 9), (7, 9), (5, 15), (13, 5), (9, 5), (11, 0)])
        shade(c, m, R('1a3a6a', '3a6ee0', '7ab8ff', 'c8e8ff', 'ffffff'), bevel=0, grad=1, base=0.65)
        c.pts([(1, 3), (2, 3), (14, 11), (13, 12)], R('3a8a7a')[0])
    elif kind == 'skeleton_lord':
        sk = m_ell(16, 16, (3, 4, 12, 13)) | m_rect(16, 16, (5, 12, 10, 14))
        shade(c, sk, R('5a5448', '8c8678', 'c2bcaa', 'e8e2d0'), bevel=1, grad=1, base=0.6)
        c.pts([(5, 8), (6, 8), (9, 8), (10, 8), (5, 9), (10, 9)], (40, 200, 220, 255))
        crown = m_poly(16, 16, [(3, 4), (3, 0), (5, 2), (7.5, 0), (10, 2), (12, 0), (12, 4)])
        shade(c, crown, R('0e0e12', '1e1e26', '30303c', '484858'), bevel=0, grad=1, base=0.5)
    elif kind == 'blood_moon_hunter':
        moon = m_circle(16, 16, 7.5, 7.5, 7) & ~m_circle(16, 16, 10.5, 5.5, 5.5)
        shade(c, moon, REDG[1:], bevel=1, grad=1, base=0.6)
        c.fill(m_line(16, 16, [(4, 13), (13, 2)], 1), IRONG[5])
    elif kind == 'nebula_eclipse_twins':
        a = m_circle(16, 16, 7.5, 7.5, 7)
        L = a & m_rect(16, 16, (0, 0, 7, 15))
        shade(c, L, R('4a5266', '6f7a92', '98a3ba', 'c4cddd', 'eef2f8'), bevel=0, grad=1, base=0.6)
        c.fill(a & ~L, (20, 8, 34, 255))
        c.fill(edge_in(a) & ~L, AMETHG[4])
    elif kind == 'moss_colossus':
        m = m_poly(16, 16, [(2, 14), (2, 6), (5, 2), (11, 2), (14, 6), (14, 14)])
        shade(c, m, STONEG[1:], bevel=1, grad=1, base=0.5)
        c.fill(m & m_rect(16, 16, (0, 0, 15, 5)), MOSSG[4])
        c.fill(m_circle(16, 16, 8, 9, 2.4), (170, 255, 80, 255)); c.px(7, 8, (240, 255, 200, 255))
    elif kind == 'frost_sorcerer':
        for a in range(0, 180, 60):
            ra = np.radians(a)
            c.fill(m_line(16, 16, [(7.5 - 6.5 * np.cos(ra), 7.5 - 6.5 * np.sin(ra)), (7.5 + 6.5 * np.cos(ra), 7.5 + 6.5 * np.sin(ra))], 2), ICEG[3])
        c.fill(m_circle(16, 16, 7.5, 7.5, 2.2), ICEG[5]); c.px(7, 7, (255, 255, 255, 255))
    elif kind == 'basalt_scorpion':
        tail = m_line(16, 16, [(3, 14), (2, 8), (5, 3), (10, 2), (13, 5)], 2)
        shade(c, tail, BASALTG, bevel=0, grad=1, base=0.6)
        sting = m_poly(16, 16, [(11, 5), (15, 7), (12, 9)])
        c.fill(sting, LAVAG[3]); c.px(14, 7, LAVAG[5])
        for p in [(3, 11), (2, 7), (5, 3)]:
            c.px(*p, LAVAG[2])
    elif kind == 'end_rift_knight':
        helm = m_poly(16, 16, [(3, 3), (12, 3), (13, 10), (8, 15), (2, 10)])
        shade(c, helm, R('07040d', '1e1230', '2c1b45', '3e2860', '573a80'), bevel=1, grad=1, base=0.55)
        c.hline(4, 11, 7, (230, 120, 255, 255)); c.pts([(7, 8), (8, 9), (7, 10)], AMETHG[4])
    elif kind == 'nebula_half':
        m = m_circle(16, 16, 7.5, 7.5, 7)
        shade(c, m, R('4a5266', '6f7a92', '98a3ba', 'c4cddd', 'eef2f8', 'ffffff'), bevel=1, grad=1, base=0.6)
        for p in [(5, 5), (10, 9), (7, 11)]:
            c.px(*p, (255, 255, 255, 255))
    elif kind == 'eclipse_half':
        m = m_circle(16, 16, 7.5, 7.5, 7)
        c.fill(m, AMETHG[4]); c.fill(m_circle(16, 16, 7.5, 7.5, 5.5), (6, 2, 10, 255))
    elif kind == 'boss_hunter':
        m = m_poly(16, 16, [(7.5, 0), (15, 7.5), (7.5, 15), (0, 7.5)])
        shade(c, m, BRASS[1:], bevel=1, grad=1, base=0.55)
        c.fill(m_poly(16, 16, [(7.5, 3), (12, 7.5), (7.5, 12), (3, 7.5)]), REDG[3]); c.px(7, 6, (255, 220, 210, 255))
    else:
        sk = m_ell(16, 16, (3, 2, 12, 12)) | m_rect(16, 16, (5, 11, 10, 14))
        shade(c, sk, R('5a5448', '8c8678', 'c2bcaa', 'e8e2d0'), bevel=1, grad=1, base=0.6)
        c.pts([(5, 7), (6, 7), (9, 7), (10, 7), (5, 8), (6, 8), (9, 8), (10, 8)], (20, 16, 14, 255))
    outline(c, c.mask(), (6, 4, 6, 255), only_outside_canvas_empty=True)
    return c


def boss_emblems():
    c = Cv(128, 32)
    for r_, key in enumerate(['row0', 'row1']):
        for i, k in enumerate(EMBLEMS[key]):
            c.paste(emb(k), i * 16, r_ * 16)
    return c
