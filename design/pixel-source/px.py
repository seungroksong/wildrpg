"""WildRPG 픽셀 아트 엔진 (작은 numpy 도구 모음).

- 모든 그림은 RGBA numpy 배열(H, W, 4)에 직접 찍는다.
- 모양은 bool 마스크로 만들고, shade()가 빛 방향(좌상단)과 가장자리 두께로
  색 단계(ramp)를 골라 칠한다. 노이즈 없이 단계 색만 쓴다(픽셀 아트 규칙).
- ramp는 어두운 색 -> 밝은 색 순서. 어두운 쪽은 푸른/보라 쪽으로, 밝은 쪽은
  노란 쪽으로 색상을 비튼다(hue shift).
"""
import numpy as np
from PIL import Image, ImageDraw

LIGHT = np.array([-0.62, -0.78])  # 좌상단에서 오는 빛 (x, y)


def hx(c, a=255):
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def R(*cols):
    return [hx(c) for c in cols]


class Cv:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)

    # ---- 기본 찍기 -------------------------------------------------
    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            if len(c) == 3:
                c = (*c, 255)
            if c[3] == 255:
                self.a[y, x] = c
            else:
                self.blend(x, y, c)

    def blend(self, x, y, c):
        src = np.array(c[:3], float)
        al = c[3] / 255
        dst = self.a[y, x].astype(float)
        if dst[3] == 0:
            self.a[y, x] = c
            return
        out = src * al + dst[:3] * (1 - al)
        self.a[y, x, :3] = out.astype(np.uint8)
        self.a[y, x, 3] = max(dst[3], c[3])

    def pts(self, lst, c):
        for x, y in lst:
            self.px(x, y, c)

    def fill(self, m, c):
        if len(c) == 3:
            c = (*c, 255)
        self.a[m] = c

    def rect(self, x, y, w, h, c):
        self.a[y:y + h, x:x + w] = c if len(c) == 4 else (*c, 255)

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def mask(self):
        return self.a[..., 3] > 0

    def paste(self, other, x, y):
        """알파를 지키며 다른 캔버스를 붙인다."""
        h, w = other.h, other.w
        src = other.a
        for yy in range(h):
            for xx in range(w):
                c = src[yy, xx]
                if c[3]:
                    self.px(x + xx, y + yy, tuple(int(v) for v in c))

    def img(self):
        return Image.fromarray(self.a, 'RGBA')

    def save(self, p):
        self.img().save(p)


# ---- 마스크 ------------------------------------------------------------
def _m(w, h, fn):
    im = Image.new('L', (w, h), 0)
    fn(ImageDraw.Draw(im))
    return np.array(im) > 127


def m_poly(w, h, pts):
    return _m(w, h, lambda d: d.polygon(pts, fill=255))


def m_ell(w, h, box):
    return _m(w, h, lambda d: d.ellipse(box, fill=255))


def m_rect(w, h, box):
    x0, y0, x1, y1 = box
    m = np.zeros((h, w), bool)
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def m_line(w, h, pts, width=1):
    return _m(w, h, lambda d: d.line(pts, fill=255, width=width))


def m_circle(w, h, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r


def shift(m, dx, dy):
    o = np.zeros_like(m)
    h, w = m.shape
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    o[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx] = m[ys0:ys1, xs0:xs1]
    return o


def erode(m, n=1):
    for _ in range(n):
        m = m & shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1)
    return m


def dilate(m, n=1, diag=False):
    for _ in range(n):
        o = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
        if diag:
            o |= shift(m, 1, 1) | shift(m, -1, -1) | shift(m, 1, -1) | shift(m, -1, 1)
        m = o
    return m


def dist(m, cap=6):
    """가장자리에서 안쪽으로의 거리 (1부터)."""
    d = np.zeros(m.shape, float)
    cur = m.copy()
    for i in range(1, cap + 1):
        d[cur] = i
        cur = erode(cur)
        if not cur.any():
            break
    return d


def edge_in(m):
    return m & ~erode(m)


def edge_out(m, diag=False):
    return dilate(m, 1, diag) & ~m


# ---- 칠하기 ------------------------------------------------------------
def shade(cv, m, ramp, bevel=2.0, grad=0.9, base=0.5, light=LIGHT, dome=0.0,
          bands=None, ofs=(0, 0)):
    """마스크 m을 ramp로 칠한다.
    bevel: 가장자리 경사 폭(px). grad: 모양 전체 좌상단->우하단 그라데이션 세기.
    dome: 구(球)처럼 둥글게. base: 중간 밝기 0..1.
    """
    if not m.any():
        return
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    ys, xs = np.nonzero(m)
    cx, cy = xs.mean() + ofs[0], ys.mean() + ofs[1]
    ext = max(xs.max() - xs.min(), ys.max() - ys.min(), 1) / 2 + 0.5
    # 전체 그라데이션
    g = ((xx - cx) * light[0] + (yy - cy) * light[1]) / ext
    val = base + 0.5 * grad * g
    # 가장자리 경사: 가장자리 픽셀이 바깥쪽을 보는 방향과 빛의 내적
    if bevel > 0:
        d = dist(m, int(np.ceil(bevel)) + 1)
        outside = ~m
        nx = np.zeros((h, w))
        ny = np.zeros((h, w))
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1)]:
            for k in range(1, int(np.ceil(bevel)) + 1):
                o = shift(outside, -dx * k, -dy * k)  # 이웃이 바깥인가
                wgt = 1.0 / k
                nx += o * dx * wgt
                ny += o * dy * wgt
        nl = np.hypot(nx, ny) + 1e-6
        dotv = -(nx / nl * light[0] + ny / nl * light[1])  # 빛을 향하면 +
        has = np.hypot(nx, ny) > 0.01
        fall = np.clip((bevel + 1 - d) / bevel, 0, 1)
        val += np.where(has, 0.42 * dotv * fall, 0)
    if dome:
        r = np.hypot(xx - cx, yy - cy) / ext
        val += dome * (0.35 - r * r * 0.6)
        val += dome * 0.5 * ((xx - cx) * light[0] + (yy - cy) * light[1]) / ext * 0.0
    n = len(ramp)
    idx = np.clip(np.round(val * (n - 1)), 0, n - 1).astype(int)
    for i in range(n):
        sel = m & (idx == i)
        cv.a[sel] = ramp[i]
    return idx


def outline(cv, m, col, diag=False, only_outside_canvas_empty=False):
    e = edge_out(m, diag)
    if only_outside_canvas_empty:
        e &= cv.a[..., 3] == 0
    cv.a[e] = col


def sel_outline(cv, m, dark, light_col=None, diag=False):
    """선택적 외곽선: 빛 받는 쪽(좌상)은 덜 어두운 색."""
    e = edge_out(m, diag)
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ys, xs = np.nonzero(m)
    cx, cy = xs.mean(), ys.mean()
    lit = ((xx - cx) * LIGHT[0] + (yy - cy) * LIGHT[1]) > 0
    cv.a[e] = dark
    if light_col is not None:
        cv.a[e & lit] = light_col


def inner_edge(cv, m, col, side='br'):
    """모양 안쪽 가장자리 한 줄 (그림자/하이라이트 띠)."""
    if side == 'br':
        e = m & (~shift(m, -1, 0) | ~shift(m, 0, -1))
    elif side == 'tl':
        e = m & (~shift(m, 1, 0) | ~shift(m, 0, 1))
    else:
        e = edge_in(m)
    cv.a[e] = col


def glow(cv, m, col, radius=2, alpha=90):
    """발광 번짐(바깥 반투명). 빈 칸에만 찍어 외곽을 해치지 않는다."""
    cur = m
    for r in range(1, radius + 1):
        ring = dilate(cur, 1, diag=(r % 2 == 0)) & ~cur
        a = int(alpha * (1 - (r - 1) / radius))
        ys, xs = np.nonzero(ring)
        for y, x in zip(ys, xs):
            if cv.a[y, x, 3] == 0:
                cv.a[y, x] = (*col[:3], a)
            else:
                cv.blend(x, y, (*col[:3], a // 2))
        cur = cur | ring


def dither(m, phase=0):
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w]
    return m & (((xx + yy + phase) % 2) == 0)


def sparkle(cv, x, y, c, big=False, core=(255, 255, 255, 255)):
    cv.px(x, y, core)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        cv.px(x + dx, y + dy, c)
    if big:
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            cv.px(x + dx, y + dy, (*c[:3], 150))


def up(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)
