"""마그마 코어 대검: 현무암 덩어리를 깎은 넓은 양손 대검. 가운데로 용암 홈이 흐르고 가드에 녹은 핵."""
from wkit import Mat, Weapon

GRIP_Y = -4


def build():
    w = Weapon('magma_greatsword', '마그마 코어 대검', [
        Mat('basalt', 'stone', '#2b2326'),
        Mat('bevel', 'metal', '#3d2a2a'),
        Mat('edge', 'metal', '#8a3b22'),
        Mat('lava', 'glow', '#ff7a1c', glow=True),
        Mat('core', 'glow', '#ffd24a', glow=True),
        Mat('iron', 'metal', '#46404a'),
        Mat('gold', 'metal', '#c98a2e'),
        Mat('wrap', 'wrap', '#4a1712'),
    ], grip=(8, GRIP_Y, 8))

    # 칼날: 밑동 13 폭, 가운데 살짝 잘록, 끝 7칸에서 뾰족
    def width(y):
        if y < 20:
            return 11.5 + (y - 4) * .03
        if y < 26:
            return 12.0 + (y - 20) * .12
        return max(1, 12.7 * (31.8 - y) / 5.8)
    w.blade(4, 32, width, ('basalt', 'bevel', 'edge'), thick=(2.8, 2.0, 1.0), core=.46)

    # 톱니: 날 양옆 아래로 꺾인 이빨
    for y in (7, 11.5):
        m = w.mark()
        hw = width(y + 1) / 2
        w.cbox((8 + hw + .6, y + 1.2, 8), (1.6, 2.6, 1.0), 'edge', ('z', 32))
        w.cbox((8 + hw + .2, y + 2.6, 8), (1.0, 1.2, 1.0), 'edge', ('z', 32))
        w.mirror_x(w.since(m))

    # 용암 홈: 가운데 줄 + 갈라지는 금
    for z in (6.45, 9.55):
        w.box((7.2, 5, z - .12), (8.8, 27, z + .12), 'lava')
        w.box((7.6, 27, z - .12), (8.4, 30, z + .12), 'lava')
        for y, side, ln in ((8, 1, 3.5), (12, -1, 4), (16, 1, 3.4), (20, -1, 3.6), (24, 1, 2.6), (27, -1, 1.8)):
            m = w.mark()
            w.cbox((8 + side * 1.9, y, z), (.7, ln, .24), 'lava', ('z', -side * 55))
            w.cbox((8 + side * 3.1, y + 1.3, z), (.6, 1.6, .24), 'lava', ('z', -side * 15))

    # 가드: 가운데 덩어리 + 위로 휜 뿔 두 쌍
    w.box((2.5, .5, 5.6), (13.5, 4.2, 10.4), 'iron')
    w.box((3.5, -.4, 6.0), (12.5, .6, 10.0), 'gold')
    w.box((3.2, 4.1, 6.2), (12.8, 4.9, 9.8), 'gold')
    m = w.mark()
    w.seg((13.2, 2.4, 8), (17.5, 4.5, 8), 2.6, 3.0, 'iron', extend=.6)
    w.seg((17.3, 4.2, 8), (19.2, 8.2, 8), 2.0, 2.4, 'iron', extend=.5)
    w.seg((19.1, 8.0, 8), (19.0, 11.4, 8), 1.2, 1.6, 'edge', extend=.3)
    w.seg((13.4, .8, 8), (16.4, -1.0, 8), 1.6, 2.2, 'iron', extend=.4)
    w.seg((16.3, -.9, 8), (17.6, -3.6, 8), 1.0, 1.4, 'edge', extend=.3)
    w.mirror_x(w.since(m))
    # 녹은 핵: 앞뒤로 튀어나온 보석 + 테
    w.box((5.6, -.1, 5.0), (10.4, 4.7, 11.0), 'gold')
    w.box((6.2, .5, 4.6), (9.8, 4.1, 11.4), 'core')
    w.box((6.9, 1.2, 4.3), (9.1, 3.4, 11.7), 'lava')

    # 손잡이 (양손), 금 고리
    w.box((6.8, -7.5, 6.8), (9.2, -.2, 9.2), 'wrap')
    for y in (-6.2, -3.4, -1.1):
        w.box((6.5, y, 6.5), (9.5, y + .9, 9.5), 'gold')
    # 손잡이 끝: 가시 박힌 현무암 + 용암 눈
    pb = -7.5
    w.box((5.6, pb - 3.6, 5.6), (10.4, pb + .2, 10.4), 'iron')
    w.box((6.4, pb - 4.6, 6.4), (9.6, pb - 3.4, 9.6), 'basalt')
    w.box((7.2, pb - 2.8, 5.2), (8.8, pb - .8, 10.8), 'lava')
    m = w.mark()
    w.seg((10.2, pb - 1.8, 8), (12.4, pb - 3.6, 8), 1.0, 1.0, 'edge', extend=.3)
    w.mirror_x(w.since(m))
    w.box((7.5, pb - 5.4, 7.5), (8.5, pb - 4.4, 8.5), 'edge')

    # 날 위로 뜬 불씨
    for p, s in (((14.2, 24, 8.5), .9), ((1.4, 27.5, 7.4), .7), ((13.0, 30.5, 8), .6)):
        w.cbox(p, (s, s, s), 'lava')

    w.hold(third_rot=(0, -90, 12), third_scale=.72, first_rot=(0, -90, 20), first_scale=.5,
           first_shift=(1.1, 2.6, 1.1), third_shift=(0, 2.0, .5))
    return w
