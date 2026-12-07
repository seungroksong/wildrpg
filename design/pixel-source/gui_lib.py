"""GUI용 재질 칠하기 도구 (나무 판자, 심층암 벽돌, 양피지, 벨벳, 황동 장식 등)."""
import numpy as np
from px import *

# ---- 재질 팔레트 --------------------------------------------------------
OAK = R('1a0d07', '2e170c', '472412', '603219', '7a4322', '96562d', 'b06c3b')
WALNUT = R('120806', '22100a', '341a10', '482516', '5d311d', '754026')
PARCH = R('5a3a20', '8a6038', 'b48a55', 'd2ab72', 'e6c891', 'f3dfb2', 'fbf0d4')
BRASS = R('2a1606', '573010', '8a5418', 'b8801f', 'dcab33', 'f3d56a', 'fff4b8')
DSL = R('08080c', '121218', '1c1c24', '272731', '33333e', '42424e', '55555f')
EMBER = R('3a0804', '7a1406', 'b82a08', 'e8560c', 'ff8c1a', 'ffc040', 'fff0a0')
VELVET = R('1a0208', '320510', '4f0a1a', '6e1226', '8f1d34', 'b02d45', 'cf4a5e')
TEALG = R('03201f', '063b3a', '0b6464', '139797', '2dd0c6', '8ef5e6', 'e6fffb')
IRONG = R('14161f', '262a38', '3d4356', '5d6679', '8892a5', 'bfc8d6', 'eef3fa')
LEATHER = R('140806', '2a110c', '421c13', '5c281b', '783624', '944530')
STONEG = R('17171c', '2a2a31', '43434b', '5f5f68', '7f7f88', 'a3a3ab', 'cbcbd2')
MOSSG = R('0f1f0c', '1d3a14', '2f5a1c', '467d24', '68a12f', '93c63d', 'c9e86a')
ICEG = R('0e2a52', '1c4f8a', '3584c2', '5fb5e6', '98dcf6', 'd2f4ff', 'ffffff')
BASALTG = R('0b0a0d', '19161b', '28232a', '39323b', '4c444e', '625963')
LAVAG = R('5c0a06', 'a3200a', 'e0520f', 'ff8a1c', 'ffc23d', 'fff09a')
VOIDG = R('07020f', '160626', '2a0c45', '461468', '6a2296', '9a45c8', 'd294f2')
AMETHG = R('1d0a33', '3b1563', '612596', '8b3ec4', 'b46ee6', 'dca6ff', 'f6e6ff')
REDG = R('2b0508', '5c0b12', '8f1420', 'c42330', 'e8504a', 'ff8f7a')
GREENG = R('06200c', '0d3d17', '17642a', '22913d', '3fc25a', '8ef59a')
YELLOWG = R('3a2604', '6e4a08', 'a8760e', 'dca318', 'f8cc3a', 'fff09a')
BLUEG = R('0a1233', '15256b', '2242a6', '3a6ee0', '6ea2f5', 'b4d6ff')
CORK = R('3a220f', '5a3618', '7a4c24', '976434', 'b07c48')


def rng(seed):
    return np.random.default_rng(seed)


def bevel_box(c, x, y, w, h, light, dark, t=1):
    for i in range(t):
        c.hline(x + i, x + w - 1 - i, y + i, light)
        c.vline(x + i, y + i, y + h - 1 - i, light)
        c.hline(x + i, x + w - 1 - i, y + h - 1 - i, dark)
        c.vline(x + w - 1 - i, y + i, y + h - 1 - i, dark)


def border(c, x, y, w, h, col):
    c.hline(x, x + w - 1, y, col)
    c.hline(x, x + w - 1, y + h - 1, col)
    c.vline(x, y, y + h - 1, col)
    c.vline(x + w - 1, y, y + h - 1, col)


def inset(c, x, y, w, h, fill, shadow, light, edge=None):
    """움푹 들어간 칸: 위/왼쪽 그림자, 아래/오른쪽 밝은 테."""
    c.rect(x, y, w, h, fill)
    c.hline(x, x + w - 1, y, shadow)
    c.vline(x, y, y + h - 1, shadow)
    c.hline(x + 1, x + w - 1, y + 1, (*shadow[:3], 140))
    c.vline(x + 1, y + 1, y + h - 1, (*shadow[:3], 140))
    c.hline(x, x + w - 1, y + h - 1, light)
    c.vline(x + w - 1, y, y + h - 1, light)
    if edge is not None:
        border(c, x - 1, y - 1, w + 2, h + 2, edge)


def planks(c, x, y, w, h, ramp, plank=6, seed=1, vertical=False, base=(2, 3, 3, 4)):
    r = rng(seed)
    if vertical:
        tmp = Cv(h, w)
        planks(tmp, 0, 0, h, w, ramp, plank, seed, False, base)
        arr = np.transpose(tmp.a, (1, 0, 2))
        c.a[y:y + h, x:x + w] = arr
        return
    yy = y
    row = 0
    while yy < y + h:
        ph = min(plank, y + h - yy)
        xx = x
        jo = int(r.integers(0, 40))
        seg_x = x - jo
        while seg_x < x + w:
            seg_w = int(r.integers(28, 64))
            b = int(r.choice(base))
            x0, x1 = max(seg_x, x), min(seg_x + seg_w, x + w)
            if x1 > x0:
                c.rect(x0, yy, x1 - x0, ph, ramp[b])
                c.hline(x0, x1 - 1, yy, ramp[min(b + 1, len(ramp) - 1)])
                if ph > 2:
                    c.hline(x0, x1 - 1, yy + ph - 1, ramp[max(b - 1, 0)])
                # 결(grain)
                for _ in range(max(1, (x1 - x0) // 10)):
                    gx = int(r.integers(x0, max(x0 + 1, x1 - 4)))
                    gy = int(r.integers(yy + 1, max(yy + 2, yy + ph - 1)))
                    gl = int(r.integers(3, 9))
                    c.hline(gx, min(gx + gl, x1 - 1), gy, ramp[max(b - 1, 0)])
                if r.random() < 0.15 and ph >= 5 and x1 - x0 > 8:
                    kx = int(r.integers(x0 + 2, x1 - 3))
                    c.pts([(kx, yy + ph // 2), (kx + 1, yy + ph // 2)], ramp[max(b - 2, 0)])
                if seg_x + seg_w < x + w and seg_x + seg_w >= x:
                    c.vline(seg_x + seg_w, yy, yy + ph - 1, ramp[0])
            seg_x += seg_w + 1
        c.hline(x, x + w - 1, yy + ph - 1, ramp[0]) if ph == plank else None
        yy += plank
        row += 1


def bricks(c, x, y, w, h, ramp, bw=12, bh=6, seed=2, mortar=0):
    r = rng(seed)
    c.rect(x, y, w, h, ramp[mortar])
    row = 0
    yy = y
    while yy < y + h:
        off = (bw // 2) * (row % 2)
        xx = x - off
        while xx < x + w:
            b = int(r.choice([2, 3, 3, 4]))
            x0, x1 = max(xx, x), min(xx + bw - 1, x + w)
            y0, y1 = yy, min(yy + bh - 1, y + h)
            if x1 > x0 and y1 > y0:
                c.rect(x0, y0, x1 - x0, y1 - y0, ramp[b])
                c.hline(x0, x1 - 1, y0, ramp[min(b + 1, len(ramp) - 1)])
                c.vline(x0, y0, y1 - 1, ramp[min(b + 1, len(ramp) - 1)])
                c.hline(x0, x1 - 1, y1 - 1, ramp[max(b - 1, 1)])
                for _ in range(2):
                    sx = int(r.integers(x0, x1))
                    sy = int(r.integers(y0, y1))
                    c.px(sx, sy, ramp[max(b - 1, 1)])
            xx += bw
        yy += bh
        row += 1


def parchment(c, x, y, w, h, ramp=PARCH, seed=3, edge=3):
    r = rng(seed)
    m = np.zeros((c.h, c.w), bool)
    m[y:y + h, x:x + w] = True
    c.fill(m, ramp[4])
    # 얼룩 (작고 옅게) + 섬유 점
    for _ in range(max(1, w * h // 1800)):
        cx, cy = r.integers(x + 4, x + w - 4), r.integers(y + 4, y + h - 4)
        rr = r.integers(2, 6)
        bl = m_circle(c.w, c.h, cx, cy, rr) & m
        c.fill(dither(bl, int(r.integers(0, 2))), ramp[3])
    for _ in range(w * h // 60):
        fx, fy = r.integers(x, x + w), r.integers(y, y + h)
        c.px(int(fx), int(fy), ramp[5] if r.random() < 0.6 else ramp[3])
    # 가장자리 그을림
    d = dist(m, edge + 1)
    c.fill(m & (d <= edge) & (d > 1), ramp[3])
    c.fill(dither(m & (d == edge + 1), 0), ramp[3])
    c.fill(m & (d == 1), ramp[2])


def velvet(c, x, y, w, h, ramp=VELVET, period=7, seed=4):
    for xx in range(x, x + w):
        s = np.sin((xx - x) / period * np.pi)
        for yy in range(y, y + h):
            v = 3 + s * 1.3 + ((yy - y) / max(h, 1)) * -0.6
            i = int(np.floor(v + (0.5 if (xx + yy) % 2 else 0)))
            c.px(xx, yy, ramp[max(1, min(len(ramp) - 2, i))])


def rivet(c, x, y, ramp=BRASS):
    c.px(x, y, ramp[5])
    c.px(x + 1, y, ramp[3])
    c.px(x, y + 1, ramp[3])
    c.px(x + 1, y + 1, ramp[1])


def corner_cap(c, x, y, flip_x=False, flip_y=False, ramp=BRASS, size=9):
    """L자 황동 모서리 장식."""
    t = Cv(size, size)
    m = m_poly(size, size, [(0, 0), (size, 0), (size, 3), (3, 3), (3, size), (0, size)])
    m |= m_poly(size, size, [(3, 3), (6, 3), (3, 6)])
    shade(t, m, ramp[1:], bevel=1, grad=1, base=0.55)
    t.a[edge_in(m) & ~shift(m, 1, 1)] = ramp[0]
    rivet(t, 1, 1, ramp)
    arr = t.a
    if flip_x:
        arr = arr[:, ::-1]
    if flip_y:
        arr = arr[::-1]
    t.a = arr.copy()
    c.paste(t, x, y)


def frame_band(c, x, y, w, h, t, fill_fn, outline_col, lip_light, lip_dark):
    """두께 t의 테두리 띠를 fill_fn으로 채우고 바깥 외곽선/안쪽 입술을 그린다."""
    tmp = Cv(c.w, c.h)
    fill_fn(tmp, x, y, w, h)
    m = np.zeros((c.h, c.w), bool)
    m[y:y + h, x:x + w] = True
    m[y + t:y + h - t, x + t:x + w - t] = False
    c.a[m] = tmp.a[m]
    border(c, x, y, w, h, outline_col)
    bevel_box(c, x + 1, y + 1, w - 2, h - 2, lip_light, lip_dark)
    # 안쪽 가장자리
    bevel_box(c, x + t - 1, y + t - 1, w - 2 * t + 2, h - 2 * t + 2, lip_dark, lip_light)
    border(c, x + t - 1, y + t - 1, w - 2 * t + 2, h - 2 * t + 2, outline_col) if False else None


def slot(c, x, y, s=18, fill=None, dark=None, light=None):
    fill = fill or (0x2a, 0x22, 0x1c, 255)
    dark = dark or (0x10, 0x0b, 0x08, 255)
    light = light or (0x9a, 0x7a, 0x55, 255)
    inset(c, x, y, s, s, fill, dark, light)


def flame(c, x, y, w, h, ramp=EMBER, seed=5):
    """위로 타오르는 불꽃 (x,y = 바닥 왼쪽 위 모서리 기준 박스)."""
    r = rng(seed)
    for xx in range(w):
        cx = (xx + 0.5) / w - 0.5
        hh = h * (1 - (2 * abs(cx)) ** 1.6) * (0.75 + 0.25 * r.random())
        for k in range(int(hh)):
            t = k / max(hh, 1)
            i = int(round((1 - t) * 4 + (1 - 2 * abs(cx)) * 1.5))
            yy = y + h - 1 - k
            c.px(x + xx, yy, ramp[max(1, min(len(ramp) - 1, i))])


def chain(c, x, y0, y1, ramp=IRONG):
    y = y0
    k = 0
    while y < y1:
        if k % 2 == 0:
            # 세로 고리
            c.pts([(x, y), (x + 1, y), (x - 1, y + 1), (x + 2, y + 1), (x - 1, y + 2), (x + 2, y + 2), (x, y + 3), (x + 1, y + 3)], ramp[4])
            c.pts([(x - 1, y + 1), (x - 1, y + 2)], ramp[5])
            c.pts([(x + 2, y + 2), (x + 1, y + 3)], ramp[2])
        else:
            c.pts([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], ramp[3])
            c.px(x, y, ramp[5])
        y += 3
        k += 1


def lantern(c, x, y, glow_ramp=EMBER, metal=IRONG):
    """12x18 랜턴 (x,y 왼쪽 위)."""
    c.pts([(x + 5, y), (x + 6, y)], metal[3])
    c.pts([(x + 4, y + 1), (x + 7, y + 1)], metal[3])
    cap = m_poly(c.w, c.h, [(x + 2, y + 2), (x + 9, y + 2), (x + 11, y + 5), (x, y + 5)])
    shade(c, cap, metal[1:], bevel=0, grad=1, base=0.5)
    glass = m_rect(c.w, c.h, (x + 1, y + 6, x + 10, y + 14))
    shade(c, glass, glow_ramp[2:], bevel=0, grad=0.4, base=0.6, dome=1.0)
    for xx in (x + 1, x + 5, x + 6, x + 10):
        c.vline(xx, y + 6, y + 14, metal[2])
    c.pts([(x + 3, y + 9), (x + 3, y + 10), (x + 8, y + 10)], glow_ramp[5])
    base = m_rect(c.w, c.h, (x, y + 15, x + 11, y + 17))
    shade(c, base, metal[1:], bevel=0, grad=1, base=0.5)
    glow(c, glass, glow_ramp[4], radius=2, alpha=50)
    border_m = cap | glass | base
    outline(c, border_m, metal[0], only_outside_canvas_empty=True)


def gem(c, x, y, ramp, s=3):
    m = m_rect(c.w, c.h, (x, y, x + s - 1, y + s - 1))
    shade(c, m, ramp[2:], bevel=0, grad=1, base=0.6)
    c.px(x, y, ramp[-1])
    outline(c, m, ramp[0], only_outside_canvas_empty=False)


def tab(c, x, y, w, h, body_ramp, active=False, trim=BRASS, side='left'):
    """왼쪽 책갈피 탭."""
    m = m_rect(c.w, c.h, (x + 2, y, x + w - 1, y + h - 1))
    m |= m_rect(c.w, c.h, (x, y + 2, x + 1, y + h - 3))
    m |= m_rect(c.w, c.h, (x + 1, y + 1, x + 1, y + h - 2))
    shade(c, m, body_ramp, bevel=1.5, grad=0.9, base=0.6 if active else 0.42)
    # 장식 줄
    c.vline(x + 3, y + 3, y + h - 4, trim[4] if active else trim[2])
    outline(c, m, body_ramp[0], only_outside_canvas_empty=True)
