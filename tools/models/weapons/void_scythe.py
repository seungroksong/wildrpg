"""공허 균열 대낫: 갈라진 두 겹 초승달 날 (사이로 공허가 빛남), 등에 가시, 공허의 눈 머리와 가시 왕관,
자루를 감도는 빛 고리, 머리에서 늘어진 찢긴 천."""
import math

from wkit import Mat, Weapon


def build():
    w = Weapon('void_scythe', '공허 균열 대낫', [
        Mat('obsidian', 'stone', '#1d1629'),
        Mat('blade', 'metal', '#3e2c63'),
        Mat('edge', 'crystal', '#c39cff'),
        Mat('rift', 'glow', '#c58cff', glow=True),
        Mat('eye', 'glow', '#fff2ff', glow=True),
        Mat('silver', 'metal', '#a39dbd'),
        Mat('cloth', 'flat', '#4b2a73'),
        Mat('wrap', 'wrap', '#2c1f44'),
    ], grip=(9, -2, 8))

    # ---- 자루: 마디마다 살짝 비튼 흑요석
    for i, y in enumerate(range(-14, 23, 3)):
        a = 12 if i % 2 else -12
        w.cbox((9, y + 1.5, 8), (1.9, 3.1, 1.9), 'obsidian', ('y', a))
    w.box((7.9, -6, 6.9), (10.1, 2.5, 9.1), 'wrap')
    for y in (-8, 3.5, 11, 18):
        w.box((7.7, y, 6.7), (10.3, y + .8, 9.3), 'silver')
        w.box((8.4, y + .1, 6.3), (9.6, y + .7, 9.7), 'rift')
    # 떠 있는 빛 고리 둘
    w.ring((9, 7.5, 8), 1.8, .45, 'rift')
    w.ring((9, 14.5, 8), 1.6, .4, 'rift')
    # 자루 끝: 공허 수정 창끝 + 작은 날개 가시
    w.box((7.6, -13.4, 6.6), (10.4, -11.6, 9.4), 'silver')
    w.box((8.2, -15.4, 7.2), (9.8, -13.4, 8.8), 'rift')
    w.box((8.6, -16, 7.6), (9.4, -15.4, 8.4), 'eye')
    m = w.mark()
    w.seg((10.2, -12.4, 8), (12.4, -14.6, 8), .9, .8, 'edge', extend=.2)
    w.mirror_x(w.since(m), cx=9)

    # ---- 머리: 덩어리 + 눈 + 가시 왕관
    w.box((5.8, 22.6, 5.6), (12.2, 29.4, 10.4), 'obsidian')
    w.box((5.4, 22.0, 6.0), (12.6, 23.0, 10.0), 'silver')
    w.box((5.4, 29.0, 6.0), (12.6, 30.0, 10.0), 'silver')
    w.box((7.2, 24.2, 5.1), (10.8, 27.8, 10.9), 'rift')
    w.box((8.2, 25.2, 4.8), (9.8, 26.8, 11.2), 'eye')
    for x, h, a in ((6.2, 1.8, 20), (8.0, 2.0, 0), (9.6, 2.0, 0), (11.4, 1.8, -20)):
        w.cbox((x + .4, 30 + h / 2, 8), (.9, h, .9), 'edge', ('z', a))

    # ---- 큰 날: 바깥 날 + 공허 틈 + 안쪽 날 (두 겹), 등에 가시
    cx, cy, R = 7.0, 10.4, 17.2
    n = 12

    def arc(t, r):
        ang = math.radians(100 + 86 * t)
        return cx + r * math.cos(ang) * (1 + .12 * t), cy + r * math.sin(ang) * .95

    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        wd = 5.4 * (1 - t0) ** .7 + .7
        # 바깥 날
        p, q = arc(t0, R), arc(t1, R)
        w.seg((*p, 8), (*q, 8), wd, 1.4, 'blade', extend=.3)
        # 공허 틈 (빛남)
        gap = R - wd / 2 - .45
        if t0 < .9:
            p, q = arc(t0, gap), arc(t1, gap)
            w.seg((*p, 8), (*q, 8), .9, .8, 'rift', extend=.3)
        # 안쪽 날 (더 얇게) + 날끝 선
        iw = wd * .55
        r_in = gap - .45 - iw / 2
        if iw > .6 and t0 < .85:
            p, q = arc(t0, r_in), arc(t1, r_in)
            w.seg((*p, 8), (*q, 8), iw, 1.0, 'blade', extend=.3)
            p, q = arc(t0, r_in - iw / 2), arc(t1, r_in - iw / 2)
            w.seg((*p, 8), (*q, 8), .55, .6, 'edge', extend=.2)
        # 등 가시
        if i in (1, 3, 5, 7):
            p = arc(t0 + .5 / n, R + wd / 2 - .3)
            o = arc(t0 + .5 / n, R + wd / 2 + 2.8 - i * .2)
            w.seg((*p, 8), (o[0] + 1.0, o[1] + .6, 8), 1.1, .8, 'edge', extend=.2)
    tip = arc(1, R)
    w.seg((*tip, 8), (tip[0] + 1.6, tip[1] - 3.0, 8), .8, .6, 'edge')

    # 뒤쪽 갈고리 (+x)
    w.seg((12.0, 26.5, 8), (16.5, 28.6, 8), 2.6, 1.2, 'blade', extend=.4)
    w.seg((16.3, 28.6, 8), (19.0, 25.6, 8), 1.6, 1.0, 'blade', extend=.4)
    w.seg((18.8, 25.8, 8), (19.2, 23.0, 8), .9, .8, 'edge', extend=.2)
    w.seg((13.0, 27.0, 8), (17.0, 28.0, 8), .4, 1.4, 'rift', extend=.1)

    # 머리에서 늘어진 찢긴 천 두 가닥
    for x0, ln, sw in ((11.6, 9.0, 1.2), (12.8, 6.5, -1.0)):
        pts = [(x0, 23.0)]
        for k in range(1, 4):
            pts.append((x0 + math.sin(k * 1.2) * sw, 23.0 - ln * k / 3))
        for k in range(3):
            w.seg((*pts[k], 9.3), (*pts[k + 1], 9.3), 1.6 - k * .35, .3, 'cloth', extend=.2)

    # 떠 있는 균열 조각
    for p, s, a in (((1.0, 28.4, 8), 1.2, 30), ((-5.0, 24.4, 9), 1.0, -20), ((-10.5, 17.0, 7), .8, 10)):
        w.cbox(p, (s, s * 1.8, s * .6), 'rift', ('z', a))

    w.hold(third_rot=(0, -90, -60), third_scale=.82, first_rot=(0, -90, 16), first_scale=.42,
           first_shift=(1.1, 1.8, 1.1), third_shift=(0, 1.5, .5))
    return w
