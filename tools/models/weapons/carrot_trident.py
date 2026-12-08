"""황금 당근 삼지창: 뒤에 빛나는 황금 햇살 후광, 가운데 큰 황금 당근 창날과 바깥으로 휘었다 솟는 갈고리 날 둘,
잎은 뒤로 젖힌 날개, 자루는 금 리본이 감아 올라감."""
import math

from wkit import Mat, Weapon


def build():
    w = Weapon('carrot_trident', '황금 당근 삼지창', [
        Mat('gold', 'metal', '#e8b23a'),
        Mat('darkgold', 'metal', '#9c5f1a'),
        Mat('carrot', 'wood', '#ff8a1f'),
        Mat('tip', 'glow', '#fff3b0', glow=True),
        Mat('halo', 'glow', '#ffd25a', glow=True),
        Mat('leaf', 'flat', '#62c94a'),
        Mat('leafdark', 'flat', '#2f8a3a'),
        Mat('gem', 'glow', '#7ff0ff', glow=True),
        Mat('wrap', 'wrap', '#7a3b12'),
    ], grip=(8, -3, 8))

    # ---- 자루 + 감아 올라가는 금 리본
    w.box((7.1, -14, 7.1), (8.9, 17, 8.9), 'darkgold')
    w.box((6.9, -7, 6.9), (9.1, 1.5, 9.1), 'wrap')
    for k in range(9):
        y = 2.5 + k * 1.6
        a = k * 50
        x = 8 + math.cos(math.radians(a)) * 1.1
        z = 8 + math.sin(math.radians(a)) * 1.1
        w.cbox((x, y, z), (.7, 1.3, .7), 'gold')
    for y in (-9, 1.5):
        w.box((6.5, y, 6.5), (9.5, y + 1, 9.5), 'gold')
    # 자루 끝: 금 창끝
    w.box((6.6, -15.0, 6.6), (9.4, -13.6, 9.4), 'gold')
    w.box((7.4, -16, 7.4), (8.6, -15.0, 8.6), 'tip')

    # ---- 햇살 후광 (뒤쪽 z, 둥근 판 + 바늘살)
    hz = 10.2
    w.ring((8, 22.5, hz), 6.0, .7, 'halo', plane='xy')
    w.ring((8, 22.5, hz), 5.4, .6, 'halo', plane='xy', rot=45)
    for k in range(12):
        a = k * 30
        L = 3.4 if k % 2 == 0 else 2.2
        r0 = 7.0
        x0 = 8 + r0 * math.cos(math.radians(a))
        y0 = 22.5 + r0 * math.sin(math.radians(a))
        x1 = 8 + (r0 + L) * math.cos(math.radians(a))
        y1 = 22.5 + (r0 + L) * math.sin(math.radians(a))
        if y1 > 31.5 or y0 < 16.5:
            continue
        w.seg((x0, y0, hz), (x1, y1, hz), .8 if k % 2 == 0 else .6, .5, 'gold', extend=.1)

    # ---- 왕관 받침 + 보석
    w.box((2.0, 16.2, 6.0), (14.0, 18.8, 10.0), 'gold')
    w.box((3.2, 15.4, 6.4), (12.8, 16.4, 9.6), 'darkgold')
    w.box((6.4, 15.8, 5.4), (9.6, 19.4, 10.6), 'gem')
    w.box((5.8, 15.4, 5.8), (10.2, 19.8, 6.2), 'gold')
    for x in (2.6, 4.8, 11.2, 13.4):
        w.box((x - .5, 18.8, 7.5), (x + .5, 19.8, 8.5), 'tip')

    def carrot(x0, y0, x1, y1, base, ridges=(1, 3)):
        """(x0,y0)→(x1,y1) 으로 가늘어지는 당근 날 (단을 쌓음)."""
        steps = 7
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            wd = base * (1 - t0 * .8)
            p = (x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0, 8)
            q = (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1, 8)
            w.seg(p, q, wd, wd, 'carrot', extend=.1)
            if i in ridges:
                w.seg(p, (p[0] + (q[0] - p[0]) * .3, p[1] + (q[1] - p[1]) * .3, 8), wd + .4, wd + .4, 'gold')
        w.seg((x1, y1, 8), (x1 + (x1 - x0) * .12, min(31.8, y1 + (y1 - y0) * .12 + 1.4), 8), .9, .9, 'tip')

    # 가운데 큰 날
    carrot(8, 19, 8, 29.8, 5.0, ridges=(1, 3, 5))
    # 양옆: 바깥으로 휘었다가 위로 (두 토막)
    m = w.mark()
    w.seg((3.0, 18.2, 8), (-1.6, 20.0, 8), 3.0, 3.0, 'carrot', extend=.3)
    w.seg((-1.8, 19.6, 8), (-1.8, 21.0, 8), 3.6, 3.6, 'gold', extend=0)
    carrot(-1.8, 20.8, -.6, 29.0, 3.2, ridges=(2,))
    # 바깥 갈고리 가시
    w.seg((-3.2, 20.2, 8), (-5.2, 22.8, 8), 1.0, 1.0, 'gold', extend=.2)
    w.mirror_x(w.since(m))

    # ---- 잎 날개 (받침에서 위·바깥으로 젖힘, 겹겹)
    m = w.mark()
    for (p, q, wd, mat, z) in (
            ((13.6, 17.2), (18.4, 17.6), 1.8, 'leaf', 9.0),
            ((18.2, 17.6), (22.4, 20.4), 1.4, 'leaf', 9.0),
            ((22.2, 20.2), (24.4, 24.4), 1.0, 'leaf', 9.0),
            ((13.6, 16.2), (18.8, 14.4), 1.4, 'leafdark', 9.6),
            ((18.6, 14.4), (22.6, 15.4), 1.0, 'leafdark', 9.6)):
        w.seg((*p, z), (*q, z), wd, .8, mat, extend=.3)
    for p, a in (((16.4, 18.6), 30), ((20.4, 20.0), 20), ((23.0, 23.0), 0), ((17.0, 13.6), 70), ((21.0, 14.2), 60)):
        w.cbox((*p, 9.0), (.7, 2.0, .7), 'leafdark', ('z', a))
    w.mirror_x(w.since(m))

    w.hold(third_rot=(0, -90, -60), third_scale=.58, first_rot=(0, -90, 20), first_scale=.32,
           first_shift=(1.1, 1.8, 1.1), third_shift=(0, 2.0, 0))
    return w
