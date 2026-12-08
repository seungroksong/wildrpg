"""야생화 덩굴 활: 굽은 고목 활대를 덩굴이 감고, 끝마다 큰 꽃이 핌. 시위는 거미줄 실, 당기면 가시 화살."""
import math

from wkit import Mat, Weapon


def mats():
    return [
        Mat('bark', 'wood', '#6b4229'),
        Mat('barkdark', 'wood', '#3f2617'),
        Mat('vine', 'flat', '#4f9a3a'),
        Mat('leaf', 'flat', '#7acb4a'),
        Mat('petal', 'flat', '#ff8fc4'),
        Mat('petal2', 'flat', '#ffe066'),
        Mat('pollen', 'glow', '#fff3a3', glow=True),
        Mat('string', 'flat', '#f2ead8'),
        Mat('shaft', 'wood', '#c9a46b'),
    ]


def limb_points(sign):
    pts = []
    n = 8
    for i in range(n + 1):
        t = i / n
        y = 8 + sign * (3 + 16.5 * t)
        x = 8 - 3.6 * math.sin(math.pi * t * .85) + 8.2 * t ** 2.6
        pts.append((x, y))
    return pts


def flower(w, c, r, petal, center='pollen'):
    for a in range(0, 360, 60):
        x = c[0] + r * math.cos(math.radians(a))
        y = c[1] + r * math.sin(math.radians(a))
        w.cbox((x, y, c[2]), (r * 1.1, r * 1.1, .8), petal, ('z', a + 45))
    w.cbox(c, (r * .9, r * .9, 1.4), center)


def build_one(pull):
    w = Weapon('vine_bow', '야생화 덩굴 활', mats(), grip=(8, 8, 8), kind='bow')
    w.box((6.5, 4.6, 6.8), (9.5, 11.4, 9.2), 'barkdark')
    for y in (5.0, 6.8, 8.6, 10.4):
        w.cbox((8, y, 8), (3.4, .7, 2.8), 'vine', ('z', 20))
    for sign in (1, -1):
        pts = limb_points(sign)
        for i in range(len(pts) - 1):
            t = i / (len(pts) - 1)
            wd = 2.8 - 1.5 * t
            w.seg((*pts[i], 8), (*pts[i + 1], 8), wd, 2.2 - .8 * t, 'bark', extend=.35)
            # 감긴 덩굴 + 잎
            p, q = pts[i], pts[i + 1]
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            ang = math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))
            w.cbox((mx, my, 8), (wd + .5, .6, 2.6 - .8 * t), 'vine', ('z', ang + 35 * sign))
            if i % 2 == 1:
                side = -1 if i % 4 == 1 else 1
                w.cbox((mx - 2.2, my + sign * .6, 8 + side * .4), (2.6, 1.2, .5), 'leaf', ('z', -30 * sign))
        end = pts[-1]
        flower(w, (end[0] - .4, end[1] - sign * 1.0, 9.4), 1.6, 'petal')
        mid = pts[4]
        flower(w, (mid[0] - 1.6, mid[1], 9.3), 1.1, 'petal2')
    flower(w, (5.6, 8, 9.6), 1.2, 'petal')
    top, bot = limb_points(1)[-1], limb_points(-1)[-1]
    notch = (top[0] + pull, 8)
    for tip in (top, bot):
        w.seg((*tip, 8), (*notch, 8), .3, .3, 'string')
    if pull > 0:
        L = 18 + pull
        x0 = notch[0]
        w.box((x0 - L, 7.7, 7.7), (x0, 8.3, 8.3), 'shaft')
        w.box((x0 - L - 2.4, 7.4, 7.4), (x0 - L, 8.6, 8.6), 'barkdark')
        w.cbox((x0 - L - 1.2, 8, 8), (1.6, 1.6, .5), 'petal', ('z', 45))
        for d in (-1, 1):
            w.box((x0 - 3.0, 8 + d * .3, 7.9), (x0 - .4, 8 + d * 1.3, 8.1), 'leaf')
    w.hold(third_rot=(-75, -100, -36), third_scale=.66, first_rot=(0, -69, 15), first_scale=.45,
           first_shift=(-2.45, 3.4, 1.1))
    return w


def build_stages():
    return {'': build_one(0), '_draw_0': build_one(2.5), '_draw_1': build_one(5), '_draw_2': build_one(7)}
