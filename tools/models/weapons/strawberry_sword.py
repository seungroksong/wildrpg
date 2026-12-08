"""딸기 롤케이크 대검: 크림 소용돌이 스펀지 날 양옆에 바삭한 웨하스 날, 초코 시럽 지그재그, 박힌 딸기 조각.
끝은 크림 얹은 통딸기, 가드는 큰 리본과 마카롱 날개, 주위에 스프링클이 떠다님."""
import math

from wkit import Mat, Weapon


def build():
    w = Weapon('strawberry_sword', '딸기 롤케이크 대검', [
        Mat('sponge', 'cake', '#f4c67c'),
        Mat('crust', 'cake', '#c47a3a'),
        Mat('wafer', 'wrap', '#f3d58f'),
        Mat('cream', 'flat', '#fff6ea'),
        Mat('pinkcream', 'flat', '#ffb0c6'),
        Mat('choco', 'metal', '#5a2e1c'),
        Mat('berry', 'seeds', '#e5304a'),
        Mat('leaf', 'flat', '#4fb548'),
        Mat('ribbon', 'metal', '#ff6f9e'),
        Mat('macaron', 'cake', '#a8e0c8'),
        Mat('stick', 'wrap', '#f6d7a6'),
        Mat('sprinkle', 'glow', '#fff4a0', glow=True),
        Mat('sprinkle2', 'glow', '#8fe9ff', glow=True),
        Mat('sprinkle3', 'glow', '#ffa0e0', glow=True),
    ], grip=(8, -4, 8))

    def width(y):
        return 8.2 if y < 18 else max(1, 8.2 * (28.5 - y) / 10.5)

    # ---- 칼날: 스펀지 몸통 (가장자리 구운 껍질)
    w.blade(4, 28.0, width, ('sponge', 'sponge', 'crust'), thick=(4.2, 3.4, 2.4), core=.55)
    # 웨하스 날 테두리 (얇고 넓게, 위로 갈수록 뾰족 → 칼 모양)
    def wafer(y):
        return 11.0 if y < 18 else max(1, 11.0 * (29.5 - y) / 11.5)
    w.blade(4.6, 29.5, wafer, ('wafer', 'wafer', 'crust'), thick=(1.4, 1.2, .8), core=.8)
    for z, dz in ((5.85, -1), (10.15, 1)):
        # 크림 소용돌이 띠 (사선)
        for y0 in (7.0, 12.0, 17.0):
            wd = width(y0)
            w.cbox((8, y0, z), (wd * 1.0, 1.8, .2), 'cream', ('z', 24))
            w.cbox((8.3, y0 + 1.5, z), (wd * .84, 1.0, .16), 'pinkcream', ('z', 24))
        # 초코 시럽 지그재그
        pts = [(6.4, 24.4), (9.8, 23.0), (5.4, 21.4), (10.6, 19.8), (4.8, 18.4), (11.2, 17.0)]
        for i in range(len(pts) - 1):
            w.seg((*pts[i], z + dz * .15), (*pts[i + 1], z + dz * .15), .7, .2, 'choco', extend=.2)
        # 박힌 딸기 조각 (빨강 테 + 흰 속)
        for x, y in ((6.0, 9.8), (10.0, 14.6), (8.0, 20.4)):
            w.box((x - 1.3, y - 1.3, z - .25 + dz * .1), (x + 1.3, y + 1.3, z + .25 + dz * .1), 'berry')
            w.box((x - .6, y - .6, z - .3 + dz * .12), (x + .6, y + .6, z + .3 + dz * .12), 'pinkcream')

    # ---- 칼끝: 크림 받침 + 통딸기 + 잎 왕관
    for k, (s, h) in enumerate(((6.6, 1.0), (5.6, .9), (4.4, .8))):
        y = 27.0 + k * .8
        w.box((8 - s / 2, y, 8 - s / 2.2), (8 + s / 2, y + h, 8 + s / 2.2), 'cream')
    for y, wd in ((29.0, 5.4), (29.7, 4.8), (30.4, 3.8), (31.0, 2.8), (31.5, 1.6)):
        w.box((8 - wd / 2, y, 8 - wd / 2.4), (8 + wd / 2, min(32, y + .75), 8 + wd / 2.4), 'berry')
    for ang in (-60, -25, 25, 60):
        w.cbox((8, 29.0, 8), (1.0, 3.4, 5.0), 'leaf', ('z', ang))

    # ---- 가드: 크림 구름 + 큰 리본 + 마카롱 날개
    w.box((1.6, 1.0, 5.2), (14.4, 4.0, 10.8), 'cream')
    for x in (3.0, 6.0, 10.0, 13.0):
        w.cbox((x, 4.2, 8), (2.4, 1.4, 4.6), 'cream')
    w.box((3.4, 3.6, 5.6), (12.6, 4.4, 10.4), 'pinkcream')
    m = w.mark()
    # 마카롱 (두 겹 쿠키 + 크림)
    for dy, mat in ((0, 'macaron'), (1.3, 'cream'), (2.0, 'macaron')):
        h = 1.3 if mat == 'macaron' else .7
        w.box((15.0, 1.0 + dy, 5.4), (19.6, 1.0 + dy + h, 10.6), mat)
    w.cbox((20.8, 4.6, 8), (2.0, 2.2, 2.0), 'berry')
    w.cbox((20.8, 6.0, 8), (1.4, .7, 1.4), 'leaf')
    w.mirror_x(w.since(m))
    # 큰 리본 (앞뒤)
    for z, dz in ((4.4, -1), (11.6, 1)):
        w.cbox((8, 2.4, z), (1.8, 1.8, 1.2), 'ribbon')
        m = w.mark()
        w.seg((9.0, 2.6, z), (12.2, 4.4, z), 2.2, 1.0, 'ribbon', extend=.2)
        w.seg((12.0, 4.4, z), (12.4, 2.0, z), 1.1, .9, 'ribbon', extend=.2)
        w.seg((8.6, 1.6, z), (10.0, -2.4, z), 1.1, .8, 'ribbon', extend=.2)
        w.mirror_x(w.since(m))

    # ---- 손잡이 = 빼빼로 + 마카롱 손잡이끝
    w.box((6.9, -8.0, 6.9), (9.1, 1.2, 9.1), 'stick')
    w.box((6.6, -2.4, 6.6), (9.4, 1.0, 9.4), 'choco')
    for dy, mat in ((-10.8, 'ribbon'), (-9.4, 'cream'), (-8.6, 'ribbon')):
        h = 1.4 if mat == 'ribbon' else .8
        w.box((4.8, dy, 5.0), (11.2, dy + h, 11.0), mat)
    w.cbox((8, -11.8, 8), (1.6, 1.6, 1.6), 'berry')

    # ---- 떠다니는 스프링클
    for p, mat, a in (((0.4, 14.0, 7.2), 'sprinkle', 30), ((15.8, 19.5, 8.8), 'sprinkle2', -40),
                      ((1.2, 22.5, 8.6), 'sprinkle3', 60), ((15.0, 11.0, 7.4), 'sprinkle', 10),
                      ((13.2, 30.0, 8.2), 'sprinkle2', 45)):
        w.cbox(p, (.5, 1.4, .5), mat, ('z', a))

    w.hold(third_rot=(0, -90, -35), third_scale=.55, first_rot=(0, -90, 20), first_scale=.32,
           first_shift=(1.1, 1.8, 1.1), third_shift=(0, 2.0, .5))
    return w
