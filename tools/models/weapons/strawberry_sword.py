"""딸기 롤케이크 대검: 크림을 짜 올린 롤케이크 칼날, 끝은 통딸기, 가드는 크림 구름과 리본."""
from wkit import Mat, Weapon


def build():
    w = Weapon('strawberry_sword', '딸기 롤케이크 대검', [
        Mat('sponge', 'cake', '#f2c27a'),
        Mat('crust', 'cake', '#c9803f'),
        Mat('cream', 'flat', '#fff6ea'),
        Mat('pinkcream', 'flat', '#ffb3c8'),
        Mat('berry', 'seeds', '#e8344e'),
        Mat('leaf', 'flat', '#4fb548'),
        Mat('ribbon', 'metal', '#ff6f9e'),
        Mat('stick', 'wrap', '#f6d7a6'),
        Mat('sugar', 'glow', '#fffbe8', glow=True),
    ], grip=(8, -4, 8))

    # 칼날 = 롤케이크: 스펀지 날, 가장자리는 구운 껍질, 앞뒤로 사선 크림 소용돌이
    def width(y):
        return 10.5 - (y - 4) * .08
    w.blade(4, 26.5, width, ('sponge', 'sponge', 'crust'), thick=(4.0, 3.2, 2.0), core=.5)
    for z in (5.9, 10.1):
        for y0 in (7.5, 13.5, 19.5):
            wd = width(y0)
            w.cbox((8, y0, z), (wd * 1.02, 1.7, .2), 'cream', ('z', 24))
            w.cbox((8.3, y0 + 1.5, z), (wd * .86, 1.0, .16), 'pinkcream', ('z', 24))
    # 양쪽 날: 크림 방울 + 반 딸기
    for y in range(6, 26, 3):
        hw = width(y) / 2
        for side in (-1, 1):
            w.cbox((8 + side * (hw + .5), y, 8), (2.0, 2.2, 3.0), 'cream')
            if y % 6 == 0:
                w.cbox((8 + side * (hw + 1.3), y + 1.4, 8), (1.6, 1.8, 1.8), 'berry')
    # 크림 위 슈가 반짝이
    for p in ((2.4, 9, 7.4), (13.6, 15, 8.6), (2.6, 21, 8.8), (13.5, 23.5, 7.2)):
        w.cbox(p, (.6, .6, .6), 'sugar')

    # 칼끝 = 통딸기 (아래 넓고 위로 뾰족) + 잎 왕관
    for y, wd in ((26.0, 9.4), (27.4, 8.4), (28.6, 7.0), (29.8, 5.2), (30.8, 3.4), (31.6, 1.8)):
        h = 1.4 if y < 29 else 1.0
        w.box((8 - wd / 2, y, 8 - wd / 2.6), (8 + wd / 2, min(32, y + h), 8 + wd / 2.6), 'berry')
    for ang in (-60, -25, 25, 60):
        w.cbox((8, 26.2, 8), (1.2, 4.2, 5.8), 'leaf', ('z', ang))
    w.cbox((8, 26.4, 8), (5.6, 1.0, 9.6), 'leaf')

    # 가드: 크림 구름 + 양쪽 딸기 + 리본
    w.box((2.0, 1.2, 5.4), (14.0, 4.0, 10.6), 'cream')
    w.box((3.6, 3.6, 5.8), (12.4, 4.6, 10.2), 'pinkcream')
    m = w.mark()
    w.cbox((15.0, 2.6, 8), (3.4, 3.0, 3.4), 'cream')
    w.cbox((17.4, 3.4, 8), (3.0, 3.4, 3.0), 'berry')
    w.cbox((17.4, 5.4, 8), (2.4, .8, 2.4), 'leaf')
    w.cbox((18.6, 2.0, 8), (1.4, 1.6, 2.6), 'berry')
    w.mirror_x(w.since(m))
    # 리본 (앞쪽): 매듭 + 날개 둘 + 꼬리
    w.box((7.0, 1.4, 4.6), (9.0, 3.4, 5.6), 'ribbon')
    m = w.mark()
    w.seg((9, 2.4, 5.0), (12.2, 3.8, 5.0), 2.4, .8, 'ribbon')
    w.seg((8.6, 1.6, 5.0), (10.2, -2.4, 5.0), 1.2, .7, 'ribbon')
    w.mirror_x(w.since(m))

    # 손잡이 = 빼빼로 막대 + 마카롱 손잡이끝
    w.box((6.9, -8.0, 6.9), (9.1, 1.4, 9.1), 'stick')
    w.box((6.6, -2.0, 6.6), (9.4, 1.0, 9.4), 'pinkcream')
    w.box((5.2, -11.0, 5.4), (10.8, -9.4, 10.6), 'ribbon')
    w.box((5.4, -9.6, 5.6), (10.6, -8.4, 10.4), 'cream')
    w.box((5.2, -8.6, 5.4), (10.8, -7.4, 10.6), 'ribbon')
    w.cbox((8, -11.8, 8), (1.6, 1.6, 1.6), 'berry')

    w.hold(third_rot=(0, -90, 12), third_scale=.72, first_rot=(0, -90, 20), first_scale=.5,
           first_shift=(1.1, 2.6, 1.1), third_shift=(0, 2.0, .5))
    return w
