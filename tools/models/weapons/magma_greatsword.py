"""마그마 코어 대검: 깨진 현무암 날 가운데가 갈라져 용암 심이 드러남. 달궈진 톱날, 거대한 뿔 가드, 떠다니는 바위."""
from wkit import Mat, Weapon


def build():
    w = Weapon('magma_greatsword', '마그마 코어 대검', [
        Mat('basalt', 'stone', '#2e2629'),
        Mat('rock', 'stone', '#4a3a36'),
        Mat('hot', 'metal', '#a8381c'),
        Mat('ember', 'glow', '#ff5a14', glow=True),
        Mat('lava', 'glow', '#ffae2e', glow=True),
        Mat('core', 'glow', '#fff0a0', glow=True),
        Mat('iron', 'metal', '#3d3a44'),
        Mat('gold', 'metal', '#d19a3a'),
        Mat('wrap', 'wrap', '#5a1a12'),
    ], grip=(8, -4, 8))

    # ---- 칼날: 단마다 폭이 들쭉날쭉한 깨진 돌 날
    jag = [0, .8, -.3, .6, 1.1, -.2, .5, .9, -.4, .7, .2, 1.0, -.1, .6, .9, .1, .7, -.3, .8, .4, 0, .5, .2, 0, 0, 0, 0, 0, 0]

    def width(y):
        i = int(y - 4)
        base = 11.2 if y < 25 else max(1.2, 11.2 * (32 - y) / 7)
        return base + (jag[i] if 0 <= i < len(jag) else 0)
    w.blade(4, 32, width, ('basalt', 'rock', 'hot'), thick=(3.2, 2.2, 1.0), core=.5)
    # 달궈진 날끝 선 (양쪽, 빛남) + 위로 솟은 톱니
    for y in range(5, 26, 1):
        hw = width(y + .5) / 2
        for s in (-1, 1):
            w.box((8 + s * hw - .25, y, 7.7), (8 + s * hw + .25, y + 1, 8.3), 'ember')
    # ---- 갈라진 가운데: 돌 테두리 두 줄 사이로 용암 심
    for z in (6.2, 9.8):
        dz = -1 if z < 8 else 1
        w.box((6.3, 5, z - .35), (6.9, 28, z + .35), 'iron')
        w.box((9.1, 5, z - .35), (9.7, 28, z + .35), 'iron')
        w.box((6.9, 5.5, z - .12 + dz * .1), (9.1, 27.5, z + .12 + dz * .1), 'lava')
        w.box((7.5, 27.5, z - .12 + dz * .1), (8.5, 30.5, z + .12 + dz * .1), 'lava')
        # 갈라지는 금 (돌 위)
        for y, s, ln in ((10, 1, 3.6), (15, -1, 4.0), (20, 1, 3.6), (24.5, -1, 2.6)):
            w.cbox((8 + s * 3.2, y, z + dz * .2), (.6, ln, .2), 'ember', ('z', -s * 50))
            w.cbox((8 + s * 4.4, y + 1.5, z + dz * .2), (.5, 1.6, .2), 'ember', ('z', -s * 10))
        # 룬 칸 (용암 위 금속 마디)
        for y in (8, 13, 18, 23):
            w.box((6.6, y, z - .45), (9.4, y + .6, z + .45), 'gold')

    # ---- 가드: 녹은 핵 + 위로 휜 큰 뿔 날개 + 아래 발톱
    w.box((1.5, .6, 5.2), (14.5, 4.4, 10.8), 'iron')
    w.box((2.5, -.4, 5.6), (13.5, .8, 10.4), 'gold')
    w.box((2.2, 4.2, 5.8), (13.8, 5.0, 10.2), 'gold')
    m = w.mark()
    wing = [(14.0, 2.6), (17.2, 4.0), (19.4, 6.8), (20.2, 10.0)]
    ws = [3.6, 2.8, 2.0]
    for i in range(len(wing) - 1):
        w.seg((*wing[i], 8), (*wing[i + 1], 8), ws[i], 3.2 - i * .6, 'basalt', extend=.5)
        p, q = wing[i], wing[i + 1]
        w.seg(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - .6, 8), (q[0], q[1] - .6, 8), .4, 3.5 - i * .6, 'ember', extend=.1)
    w.seg((20.2, 10.0, 8), (19.6, 12.6, 8), 1.0, 1.2, 'hot', extend=.2)
    # 작은 두 번째 뿔
    # 아래 발톱
    w.seg((14.0, 1.0, 8), (17.2, -1.4, 8), 1.8, 2.2, 'rock', extend=.4)
    w.seg((17.2, -1.4, 8), (17.8, -4.4, 8), 1.0, 1.4, 'hot', extend=.2)
    w.mirror_x(w.since(m))
    # 녹은 핵 (앞뒤로 튀어나온 단계 구) + 고리
    for s, zz in ((5.6, 6.6), (4.4, 7.6), (3.2, 8.4)):
        w.cbox((8, 2.6, 8), (s, s, zz), 'core' if s < 4 else 'lava')
    w.cbox((8, 2.6, 8), (7.6, 1.0, 7.0), 'gold')
    w.cbox((8, 2.6, 8), (1.0, 7.6, 7.0), 'gold')
    # 밑동에서 치솟는 불꽃 혀
    for x, h, z in ((4.0, 3.0, 6.2), (12.0, 2.6, 9.8), (3.4, 2.0, 9.8), (12.6, 2.2, 6.2)):
        w.box((x - .6, 5, z - .4), (x + .6, 5 + h, z + .4), 'lava')
        w.box((x - .3, 5 + h, z - .3), (x + .3, 5 + h + 1.2, z + .3), 'ember')

    # ---- 손잡이 (가시 박힌 감개) + 손잡이 끝 용암 덩이 + 늘어진 사슬
    w.box((6.8, -7.6, 6.8), (9.2, -.4, 9.2), 'wrap')
    for y in (-6.6, -4.0, -1.4):
        w.box((6.4, y, 6.4), (9.6, y + .8, 9.6), 'gold')
        w.box((5.7, y + .1, 7.6), (6.4, y + .7, 8.4), 'hot')
        w.box((9.6, y + .1, 7.6), (10.3, y + .7, 8.4), 'hot')
    pb = -7.6
    w.box((5.4, pb - 3.4, 5.4), (10.6, pb + .2, 10.6), 'iron')
    w.box((6.0, pb - 4.4, 6.0), (10.0, pb - 3.2, 10.0), 'rock')
    for zz in (5.0, 10.4):
        w.box((6.8, pb - 2.6, zz), (9.2, pb - .6, zz + .6), 'lava')
    m = w.mark()
    w.seg((10.4, pb - 1.0, 8), (13.2, pb - 3.4, 8), 1.2, 1.2, 'hot', extend=.3)
    w.mirror_x(w.since(m))
    # 사슬 (고리 셋 + 매달린 용암 돌)
    for i, (x, y) in enumerate(((10.2, pb - 4.2), (11.0, pb - 5.3), (11.6, pb - 6.4))):
        if i % 2 == 0:
            w.box((x - .7, y - .8, 7.7), (x + .7, y + .8, 8.3), 'iron')
        else:
            w.box((x - .3, y - .8, 7.3), (x + .3, y + .8, 8.7), 'iron')
    w.cbox((12.0, pb - 7.5, 8), (1.4, 1.4, 1.4), 'lava', ('z', 45))

    # ---- 떠다니는 바위 조각 (아랫면 빛남)
    for (x, y, z), s, a in (((-.8, 22, 8.6), 1.6, 20), ((16.8, 26.5, 7.4), 1.3, -30)):
        w.cbox((x, y, z), (s, s * 1.3, s), 'rock', ('z', a))
        w.cbox((x, y - s * .7, z), (s * .6, .4, s * .6), 'ember')
    for p in ((14.6, 26, 8.5), (1.4, 29.5, 7.4), (12.4, 31, 8)):
        w.cbox(p, (.6, .6, .6), 'lava')

    w.hold(third_rot=(0, -90, -35), third_scale=.55, first_rot=(0, -90, 20), first_scale=.32,
           first_shift=(1.1, 1.8, 1.1), third_shift=(0, 2.0, .5))
    return w
