"""만년설 수정 장궁: 얼음 활대 등에 큰 수정 칼날이 깃털처럼 겹쳐 솟고, 손잡이 앞엔 눈꽃 문장.
끝은 긴 고드름 창, 시위는 빛나는 서리줄, 떠다니는 얼음 조각. 당기면 얼음 화살."""
import math

from wkit import Mat, Weapon


def mats():
    return [
        Mat('ice', 'crystal', '#7cc6f0'),
        Mat('deep', 'crystal', '#3f86cc'),
        Mat('pale', 'crystal', '#c8efff'),
        Mat('frost', 'glow', '#e8fbff', glow=True),
        Mat('rune', 'glow', '#7fe8ff', glow=True),
        Mat('silver', 'metal', '#cfdcec'),
        Mat('wrap', 'wrap', '#24426e'),
        Mat('shaft', 'metal', '#dfe9f5'),
    ]


def limb_points(sign):
    pts = []
    n = 9
    for i in range(n + 1):
        t = i / n
        y = 8 + sign * (3 + 15.6 * t)
        x = 8 - 4.0 * math.sin(math.pi * t * .9) + 9.0 * t ** 3
        pts.append((x, y))
    return pts


def build_one(pull):
    w = Weapon('frost_longbow', '만년설 수정 장궁', mats(), grip=(8, 8, 8), kind='bow')
    # 손잡이 + 은 테
    w.box((6.6, 4.4, 6.9), (9.4, 11.6, 9.1), 'wrap')
    w.box((6.2, 11.0, 6.5), (9.8, 12.4, 9.5), 'silver')
    w.box((6.2, 3.6, 6.5), (9.8, 5.0, 9.5), 'silver')
    # 눈꽃 문장 (손잡이 바깥 -x 쪽, 앞에서 보이게)
    c = (4.6, 8.0, 8.0)
    w.cbox(c, (1.6, 1.6, 1.8), 'rune')
    for k in range(6):
        a = k * 60
        x1 = c[0] + 3.0 * math.cos(math.radians(a))
        y1 = c[1] + 3.0 * math.sin(math.radians(a))
        w.seg(c, (x1, y1, 8), .7, .9, 'pale', extend=0)
        mx, my = c[0] + 1.9 * math.cos(math.radians(a)), c[1] + 1.9 * math.sin(math.radians(a))
        w.cbox((mx, my, 8), (1.4, .4, .9), 'pale', ('z', a + 90))
    for sign in (1, -1):
        pts = limb_points(sign)
        for i in range(len(pts) - 1):
            t = i / (len(pts) - 1)
            wd = 2.8 - 1.5 * t
            w.seg((*pts[i], 8), (*pts[i + 1], 8), wd, 2.2 - .8 * t, 'ice', extend=.35)
            w.seg((pts[i][0] - wd * .4, pts[i][1], 8), (pts[i + 1][0] - wd * .4, pts[i + 1][1], 8), .5, 2.5 - .8 * t, 'rune', extend=.2)
            # 등(바깥 -x)으로 겹쳐 솟는 수정 칼날 (깃털처럼 끝쪽을 향해 누움)
            if 1 <= i <= 7:
                p, q = pts[i], pts[i + 1]
                dx, dy = q[0] - p[0], q[1] - p[1]
                L = math.hypot(dx, dy)
                ux, uy = dx / L, dy / L
                ln = 8.6 - abs(i - 3) * 1.1
                bx, by = p[0] - wd * .3, p[1]
                th = math.radians(10 + i * 9)
                tip = (bx - ln * math.cos(th), by + sign * ln * math.sin(th), 8)
                w.seg((bx, by, 8), tip, 2.4 - t * 1.2, .9, 'deep' if i % 2 else 'ice', extend=.3)
                w.seg((bx - .3, by + sign * .4, 8.0), tip, .5, 1.2, 'pale', extend=.1)
        # 끝: 긴 고드름 창 + 빛
        end = pts[-1]
        w.seg((*end, 8), (end[0] + 1.0, end[1] + sign * 3.0, 8), 1.4, 1.4, 'pale', extend=.2)
        w.cbox((end[0] + 1.3, end[1] + sign * 3.4, 8), (.7, .7, .7), 'frost')
        w.ring((end[0] - .2, end[1] - sign * .6, 8), .9, .35, 'silver')
    # 떠다니는 얼음 조각
    for p, s, a in (((-2.6, 24.5, 8.6), 1.2, 25), ((-3.4, -7.5, 7.4), 1.0, -20), ((0.6, 31.0, 8), .7, 45)):
        w.cbox(p, (s, s * 1.8, s), 'ice', ('z', a))
    # 시위: 끝 → 당김점 → 끝
    top, bot = limb_points(1)[-1], limb_points(-1)[-1]
    notch = (top[0] + pull, 8)
    for tip in (top, bot):
        w.seg((*tip, 8), (*notch, 8), .22, .22, 'frost')
    if pull > 0:
        L = 20 + pull
        x0 = notch[0]
        w.box((x0 - L, 7.7, 7.7), (x0, 8.3, 8.3), 'shaft')
        for k in range(3):   # 수정 촉 (단)
            s = 2.2 - k * .6
            w.box((x0 - L - 1.2 * (k + 1), 8 - s / 2, 8 - s / 2), (x0 - L - 1.2 * k, 8 + s / 2, 8 + s / 2), 'ice')
        w.box((x0 - L - 4.6, 7.7, 7.7), (x0 - L - 3.4, 8.3, 8.3), 'frost')
        for d in (-1, 1):
            w.box((x0 - 3.6, 8 + d * .3, 7.9), (x0 - .4, 8 + d * 1.6, 8.1), 'frost')
    w.hold(third_rot=(-75, -100, -36), third_scale=.85, first_rot=(0, -69, 15), first_scale=.45,
           first_shift=(-2.45, 1.6, 1.1), third_shift=(0, 3.5, 1.0))
    return w


def build_stages():
    return {'': build_one(0), '_draw_0': build_one(1.0), '_draw_1': build_one(2.0), '_draw_2': build_one(3.0)}
