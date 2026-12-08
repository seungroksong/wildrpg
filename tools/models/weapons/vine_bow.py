"""야생화 덩굴 활: 옹이진 고목 활대에 가지가 뻗고, 겹꽃이 활짝 핌. 덩굴이 늘어지고 반딧불이 떠다님.
시위는 거미줄 실, 당기면 꽃봉오리 화살."""
import math

from wkit import Mat, Weapon


def mats():
    return [
        Mat('bark', 'wood', '#6e4528'),
        Mat('barkdark', 'wood', '#3f2617'),
        Mat('moss', 'stone', '#5d8f3a'),
        Mat('vine', 'flat', '#3f8f34'),
        Mat('leaf', 'flat', '#7fd14e'),
        Mat('petal', 'flat', '#ff86bd'),
        Mat('petal2', 'flat', '#ffd85a'),
        Mat('petal3', 'flat', '#fff4fa'),
        Mat('pollen', 'glow', '#fff3a3', glow=True),
        Mat('firefly', 'glow', '#d4ff7a', glow=True),
        Mat('string', 'flat', '#f2ead8'),
        Mat('shaft', 'wood', '#c9a46b'),
    ]


def limb_points(sign):
    pts = []
    n = 8
    for i in range(n + 1):
        t = i / n
        y = 8 + sign * (3 + 15.4 * t)
        x = 8 - 3.8 * math.sin(math.pi * t * .85) + 8.6 * t ** 2.6 + math.sin(t * 9) * .5
        pts.append((x, y))
    return pts


def flower(w, c, r, outer, inner):
    """겹꽃 (앞뒤 양쪽): 바깥 꽃잎 6장 + 안쪽 5장(엇갈림) + 빛나는 꽃술."""
    for d in (1, -1):
        _flower(w, (c[0], c[1], 8 + d * (c[2] - 8)), r, outer, inner, d)


def _flower(w, c, r, outer, inner, d):
    x, y, zz = c
    for a in range(0, 360, 60):
        px, py = x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))
        w.cbox((px, py, zz), (r * 1.15, r * .85, .7), outer, ('z', a))
    for a in range(30, 390, 72):
        px, py = x + r * .55 * math.cos(math.radians(a)), y + r * .55 * math.sin(math.radians(a))
        w.cbox((px, py, zz + d * .5), (r * .8, r * .6, .6), inner, ('z', a))
    w.cbox((x, y, zz + d * .8), (r * .7, r * .7, 1.0), 'pollen')


def build_one(pull):
    w = Weapon('vine_bow', '야생화 덩굴 활', mats(), grip=(8, 8, 8), kind='bow')
    # 손잡이: 옹이 + 감긴 덩굴
    w.box((6.4, 4.4, 6.7), (9.6, 11.6, 9.3), 'barkdark')
    for y in (4.8, 6.6, 8.4, 10.2):
        w.cbox((8, y + .4, 8), (3.6, .7, 3.0), 'vine', ('z', 20))
    for sign in (1, -1):
        pts = limb_points(sign)
        for i in range(len(pts) - 1):
            t = i / (len(pts) - 1)
            wd = 3.0 - 1.6 * t
            w.seg((*pts[i], 8), (*pts[i + 1], 8), wd, 2.4 - .9 * t, 'bark', extend=.35)
            p, q = pts[i], pts[i + 1]
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            ang = math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))
            # 이끼 덩이 + 감긴 덩굴
            if i in (0, 3):
                w.cbox((mx - wd * .3, my, 8), (wd * .7, 1.6, 2.8 - t), 'moss')
            w.cbox((mx, my, 8), (wd + .5, .6, 2.8 - .9 * t), 'vine', ('z', ang + 35 * sign))
            # 뻗은 잔가지 + 잎
            if i in (1, 4):
                tw = (mx - 4.0, my + sign * 2.6, 8)
                w.seg((mx, my, 8), tw, .9, .9, 'barkdark', extend=.2)
                w.cbox((tw[0] - .6, tw[1] + sign * .4, 8.4), (2.8, 1.3, .5), 'leaf', ('z', -40 * sign))
                w.cbox((tw[0] + .4, tw[1] + sign * 1.0, 7.6), (2.2, 1.1, .5), 'leaf', ('z', 50 * sign))
            if i in (2, 5):
                w.cbox((mx - 2.3, my + sign * .4, 8.6), (3.0, 1.3, .5), 'leaf', ('z', -25 * sign))
            # 늘어진 덩굴 (바깥으로 처짐)
            if i == 2 and sign == 1:
                vx, vy = mx - 1.2, my
                for k in range(4):
                    nx, ny = vx - .6 + math.sin(k) * .4, vy - 2.2
                    w.seg((vx, vy, 8.9), (nx, ny, 8.9), .45, .45, 'vine', extend=.15)
                    if k % 2 == 1:
                        w.cbox((nx - .6, ny, 8.9), (1.4, .9, .4), 'leaf', ('z', 30))
                    vx, vy = nx, ny
                w.cbox((vx, vy - .6, 8.9), (1.2, 1.2, 1.0), 'petal2')
        end = pts[-1]
        flower(w, (end[0] - .6, end[1] - sign * 1.2, 9.4), 2.3, 'petal', 'petal3')
        flower(w, (pts[5][0] - 2.0, pts[5][1], 9.3), 1.5, 'petal2', 'petal3')
    flower(w, (4.6, 8, 9.6), 2.0, 'petal', 'petal2')
    # 반딧불
    for p in ((-1.5, 20.5, 8.6), (0.0, -6.0, 7.4), (-3.5, 11.0, 8.2), (13.0, 27.5, 8)):
        w.cbox(p, (.6, .6, .6), 'firefly')
    top, bot = limb_points(1)[-1], limb_points(-1)[-1]
    notch = (top[0] + pull, 8)
    for tip in (top, bot):
        w.seg((*tip, 8), (*notch, 8), .2, .2, 'string')
    if pull > 0:
        L = 18 + pull
        x0 = notch[0]
        w.box((x0 - L, 7.7, 7.7), (x0, 8.3, 8.3), 'shaft')
        w.box((x0 - L - 2.6, 7.2, 7.2), (x0 - L, 8.8, 8.8), 'petal')
        w.box((x0 - L - 3.4, 7.6, 7.6), (x0 - L - 2.4, 8.4, 8.4), 'pollen')
        w.cbox((x0 - L + .4, 8, 8), (1.0, 2.2, 2.2), 'leaf')
        for d in (-1, 1):
            w.box((x0 - 3.0, 8 + d * .3, 7.9), (x0 - .4, 8 + d * 1.4, 8.1), 'leaf')
    w.hold(third_rot=(-75, -100, -36), third_scale=.85, first_rot=(0, -69, 15), first_scale=.45,
           first_shift=(-2.45, 1.6, 1.1), third_shift=(0, 3.5, 1.0))
    return w


def build_stages():
    return {'': build_one(0), '_draw_0': build_one(1.0), '_draw_1': build_one(2.0), '_draw_2': build_one(3.0)}
