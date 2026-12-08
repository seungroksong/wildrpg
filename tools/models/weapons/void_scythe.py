"""공허 균열 대낫: 흑요석 자루 끝에 갈라진 공허 눈, 커다란 초승달 날이 아래로 휘고 반대쪽엔 갈고리."""
import math

from wkit import Mat, Weapon


def build():
    w = Weapon('void_scythe', '공허 균열 대낫', [
        Mat('obsidian', 'stone', '#1c1528'),
        Mat('blade', 'metal', '#3b2a5e'),
        Mat('edge', 'crystal', '#b58cff'),
        Mat('rift', 'glow', '#d6a8ff', glow=True),
        Mat('eye', 'glow', '#fff0ff', glow=True),
        Mat('silver', 'metal', '#8f8aa6'),
        Mat('wrap', 'wrap', '#2c1f44'),
    ], grip=(9, -2, 8))

    # 자루: 길고 가는 흑요석, 은 고리
    w.box((8.1, -15, 7.1), (9.9, 25, 8.9), 'obsidian')
    w.box((7.9, -6, 6.9), (10.1, 2.5, 9.1), 'wrap')
    for y in (-8, 3.5, 12, 19):
        w.box((7.6, y, 6.6), (10.4, y + 1, 9.4), 'silver')
    # 자루 끝: 공허 수정 창끝
    w.box((7.6, -13.4, 6.6), (10.4, -11.6, 9.4), 'silver')
    for y, s in ((-14.6, 1.8), (-15.6, 1.2)):
        w.box((9 - s / 2, y, 8 - s / 2), (9 + s / 2, y + 1.2, 8 + s / 2), 'rift')

    # 머리: 덩어리 + 공허의 눈
    w.box((6.0, 23.5, 5.8), (12.4, 29.5, 10.2), 'obsidian')
    w.box((6.6, 29.3, 6.4), (11.6, 30.6, 9.6), 'silver')
    w.box((7.6, 30.4, 7.2), (10.6, 32, 8.8), 'obsidian')
    w.box((7.6, 25.0, 5.3), (10.8, 28.0, 10.7), 'rift')
    w.box((8.4, 25.7, 5.0), (10.0, 27.3, 11.0), 'eye')

    # 큰 날: 머리 왼쪽(-x)에서 시작해 아래로 휘는 초승달
    pts, widths = [], []
    n = 11
    for i in range(n + 1):
        t = i / n
        ang = math.radians(100 + 85 * t)        # 왼쪽으로 뻗다가 아래로
        R = 16.5
        cx, cy = 7.0, 11.2
        pts.append((cx + R * math.cos(ang) * (1 + .12 * t), cy + R * math.sin(ang) * .95))
        widths.append(6.2 * (1 - t) ** .8 + .9)
    for i in range(n):
        p, q = pts[i], pts[i + 1]
        wd = widths[i]
        # 등(바깥) = 어두운 날, 안쪽 = 빛나는 균열 날
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L           # 안쪽 방향(원 중심 쪽)
        cx = (p[0] + q[0]) / 2
        cy = (p[1] + q[1]) / 2
        ang = math.degrees(math.atan2(-dx, dy))
        w.cbox((cx, cy, 8), (wd, L + .5, 1.4), 'blade', ('z', ang))
        ex, ey = cx + nx * (wd / 2 + .3), cy + ny * (wd / 2 + .3)
        w.cbox((ex, ey, 8), (1.0, L + .5, .8), 'edge', ('z', ang))
        if i < n - 2:
            w.cbox((cx + nx * wd * .15, cy + ny * wd * .15, 8), (.5, L * .9, 1.6), 'rift', ('z', ang + 18))
    # 날 끝 가시
    w.seg((*pts[-1], 8), (pts[-1][0] + 1.4, pts[-1][1] - 2.8, 8), .8, .6, 'edge')

    # 뒤쪽 갈고리 (+x)
    w.seg((12.0, 27.0, 8), (16.5, 29.0, 8), 2.6, 1.2, 'blade', extend=.4)
    w.seg((16.3, 29.0, 8), (19.0, 26.0, 8), 1.6, 1.0, 'blade', extend=.4)
    w.seg((18.8, 26.2, 8), (19.2, 23.4, 8), .9, .8, 'edge', extend=.2)

    # 떠 있는 균열 조각
    for p, s, a in (((1.0, 29.0, 8), 1.2, 30), ((-4.5, 25.0, 9), 1.0, -20), ((14.2, 20.5, 7), .9, 45)):
        w.cbox(p, (s, s * 1.8, s * .6), 'rift', ('z', a))

    w.hold(third_rot=(0, -90, 8), third_scale=.7, first_rot=(0, -90, 16), first_scale=.48,
           first_shift=(1.1, 2.6, 1.1), third_shift=(0, 1.5, .5))
    return w
