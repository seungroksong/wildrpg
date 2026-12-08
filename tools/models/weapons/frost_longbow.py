"""만년설 수정 장궁: 얼음 수정 활대가 뒤로 휘고 등에 고드름 가시. 시위는 빛나는 서리줄, 당기면 얼음 화살."""
import math

from wkit import Mat, Weapon

MATS = lambda: [  # noqa: E731
    Mat('ice', 'crystal', '#8fdcff'),
    Mat('deep', 'crystal', '#3d8fd1'),
    Mat('frost', 'glow', '#e8fbff', glow=True),
    Mat('silver', 'metal', '#c9d6e6'),
    Mat('wrap', 'wrap', '#2a4a78'),
    Mat('shaft', 'metal', '#dfe9f5'),
]


def limb_points(sign):
    """손잡이에서 끝까지 활대 중심선. sign=+1 위, -1 아래. 가운데는 -x 로 볼록, 끝은 +x 로 젖힘."""
    pts = []
    n = 9
    for i in range(n + 1):
        t = i / n
        y = 8 + sign * (3 + 18 * t)
        x = 8 - 4.2 * math.sin(math.pi * t * .9) + 9.6 * t ** 3
        pts.append((x, y))
    return pts


def build_one(pull):
    w = Weapon('frost_longbow', '만년설 수정 장궁', MATS(), grip=(8, 8, 8), kind='bow')
    # 손잡이
    w.box((6.6, 4.6, 6.9), (9.4, 11.4, 9.1), 'wrap')
    w.box((6.2, 10.8, 6.5), (9.8, 12.2, 9.5), 'silver')
    w.box((6.2, 3.8, 6.5), (9.8, 5.2, 9.5), 'silver')
    w.box((5.2, 6.8, 7.2), (6.6, 9.2, 8.8), 'frost')          # 손잡이 앞 수정 눈
    for a, ln in ((90, 4.6), (60, 3.4), (120, 3.4)):
        w.seg((5.6, 8, 8), (5.6 - ln * math.sin(math.radians(a)), 8 + ln * math.cos(math.radians(a)), 8), 1.3, 1.3, 'ice', extend=.2)
    for sign in (1, -1):
        pts = limb_points(sign)
        ys = [p[1] for p in pts]
        for i in range(len(pts) - 1):
            t = i / (len(pts) - 1)
            wd = 3.0 - 1.8 * t
            w.seg((*pts[i], 8), (*pts[i + 1], 8), wd, 2.2 - .9 * t, 'ice', extend=.35)
            w.seg((pts[i][0] - wd * .35, pts[i][1], 8), (pts[i + 1][0] - wd * .35, pts[i + 1][1], 8), wd * .35, 2.6 - .9 * t, 'deep', extend=.2)
            # 등(바깥 -x)으로 솟는 고드름 가시
            if i in (1, 3, 5, 7):
                p, q = pts[i], pts[i + 1]
                dx, dy = q[0] - p[0], q[1] - p[1]
                L = math.hypot(dx, dy)
                nx, ny = -dy / L * sign, dx / L * sign
                if nx > 0:
                    nx, ny = -nx, -ny
                bx, by = p[0] + nx * wd * .4, p[1] + ny * wd * .4
                ln = 5.2 - i * .4
                w.seg((bx, by, 8), (bx + nx * ln + dx / L * 2.0, by + ny * ln + dy / L * 2.0, 8), 1.8, 1.2, 'ice', extend=.3)
                w.seg((bx + nx * ln * .5, by + ny * ln * .5, 8), (bx + nx * ln + dx / L * 2.0, by + ny * ln + dy / L * 2.0, 8), .9, 1.5, 'deep', extend=.1)
                w.cbox((bx + nx * (ln + .5) + dx / L * 2.3, by + ny * (ln + .5) + dy / L * 2.3, 8), (.8, .8, .8), 'frost')
        # 끝: 젖혀진 수정 갈퀴
        end = pts[-1]
        w.seg((*end, 8), (end[0] + 1.6, end[1] + sign * 1.6, 8), 1.2, 1.4, 'deep', extend=.2)
        w.cbox((end[0] + 1.9, end[1] + sign * 1.9, 8), (.7, .7, .7), 'frost')
    # 시위: 끝 → (당김점) → 끝
    TOP, BOT = limb_points(1)[-1], limb_points(-1)[-1]
    notch = (TOP[0] + pull, 8)
    for tip in (TOP, BOT):
        w.seg((*tip, 8), (*notch, 8), .35, .35, 'frost')
    if pull > 0:
        # 얼음 화살: 당김점에서 -x 로
        L = 20 + pull
        x0 = notch[0]
        w.box((x0 - L, 7.7, 7.7), (x0, 8.3, 8.3), 'shaft')
        w.box((x0 - L - 3, 7.3, 7.3), (x0 - L, 8.7, 8.7), 'ice')
        w.box((x0 - L - 4.2, 7.6, 7.6), (x0 - L - 2.9, 8.4, 8.4), 'frost')
        for d in (-1, 1):
            w.box((x0 - 3.2, 8 + d * .3, 7.9), (x0 - .4, 8 + d * 1.4, 8.1), 'frost')
    # 크기: 바닐라 활 3인칭 회전을 그대로 쓰고 크기만 줄임
    w.hold(third_rot=(-75, -100, -36), third_scale=.62, first_rot=(0, -69, 15), first_scale=.42,
           first_shift=(-2.45, 3.4, 1.1))
    return w


def build_stages():
    st = {'': build_one(0), '_draw_0': build_one(2.5), '_draw_1': build_one(5), '_draw_2': build_one(7)}
    return st
