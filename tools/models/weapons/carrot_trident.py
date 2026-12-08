"""황금 당근 삼지창: 금 자루 위 왕관 받침, 날 셋이 황금 당근. 잎이 날개처럼 펼쳐짐."""
from wkit import Mat, Weapon


def build():
    w = Weapon('carrot_trident', '황금 당근 삼지창', [
        Mat('gold', 'metal', '#e3a92c'),
        Mat('darkgold', 'metal', '#a8681c'),
        Mat('carrot', 'wood', '#ff8a1f'),
        Mat('tip', 'glow', '#fff1a0', glow=True),
        Mat('leaf', 'flat', '#5cc245'),
        Mat('leafdark', 'flat', '#2f8a3a'),
        Mat('gem', 'glow', '#7ff0ff', glow=True),
        Mat('wrap', 'wrap', '#7a3b12'),
    ], grip=(8, -3, 8))

    # 자루
    w.box((7.1, -15, 7.1), (8.9, 18, 8.9), 'gold')
    w.box((6.9, -7, 6.9), (9.1, 1.5, 9.1), 'wrap')
    for y in (-9, 2.5, 9):
        w.box((6.6, y, 6.6), (9.4, y + 1, 9.4), 'darkgold')
    # 자루 끝: 작은 당근 꼭지
    w.box((6.6, -15.8, 6.6), (9.4, -14.4, 9.4), 'darkgold')

    # 왕관 받침 + 보석
    w.box((1.2, 17.2, 6.0), (14.8, 19.8, 10.0), 'gold')
    w.box((4.0, 16.4, 6.6), (12.0, 17.4, 9.4), 'darkgold')
    w.box((6.6, 17.0, 5.6), (9.4, 20.2, 10.4), 'gem')
    for x in (3.4, 6.0, 10.0, 12.6):
        w.box((x - .5, 19.6, 7.5), (x + .5, 20.6, 8.5), 'darkgold')

    def carrot(cx, y0, length, base, lean=0):
        """y0 에서 위로 가늘어지는 당근 (단을 쌓음) + 빛나는 끝 + 주름."""
        steps = 7
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            wd = base * (1 - t0 * .82)
            ya, yb = y0 + length * t0, y0 + length * t1
            x = cx + lean * t0 * length
            w.box((x - wd / 2, ya, 8 - wd / 2), (x + wd / 2, yb + .05, 8 + wd / 2), 'carrot')
            if i in (1, 3):
                w.box((x - wd / 2 - .15, ya + .4, 8 - wd / 2 - .15), (x + wd / 2 + .15, ya + .8, 8 + wd / 2 + .15), 'darkgold')
        tx = cx + lean * length
        w.box((tx - .5, y0 + length, 7.5), (tx + .5, min(32, y0 + length + 1.6), 8.5), 'tip')

    carrot(8, 19.8, 10.6, 4.8)
    m = w.mark()
    carrot(3.6, 19.4, 8.8, 3.8, lean=-.07)
    w.mirror_x(w.since(m))

    # 잎 날개: 받침 양옆으로 펼친 당근 잎 (겹겹)
    m = w.mark()
    w.seg((13, 18.4, 8), (18.6, 22.6, 8), 1.6, 1.0, 'leaf', extend=.4)
    w.seg((18.4, 22.4, 8), (20.2, 25.6, 8), 1.1, .9, 'leaf', extend=.3)
    w.seg((13, 17.6, 8.4), (19.4, 18.6, 8.4), 1.4, .9, 'leafdark', extend=.4)
    w.seg((19.2, 18.6, 8.4), (23.0, 21.4, 8.4), 1.0, .8, 'leafdark', extend=.3)
    w.seg((12.6, 16.8, 7.6), (17.0, 14.2, 7.6), 1.2, .8, 'leaf', extend=.3)
    for p, a in (((16.4, 21.6, 8), 40), ((21.0, 20.2, 8.4), 55), ((15.6, 15.0, 7.6), -50)):
        w.cbox(p, (.6, 2.2, .7), 'leafdark', ('z', a))
    w.mirror_x(w.since(m))

    w.hold(third_rot=(0, 60, 0), third_scale=.72, first_rot=(0, -90, 20), first_scale=.5,
           first_shift=(1.1, 2.6, 1.1), third_shift=(0, 2.0, 0))
    return w
