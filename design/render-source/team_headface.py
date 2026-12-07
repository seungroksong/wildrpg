"""Team headface: head/face cosmetics h2 h5 h6 f1 f2 f3 f4 f6.
Run: cd design/render-source && python3 team_headface.py
"""
import math, random, os
from PIL import Image
from eng import V
from wings import pip, segpts

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cosmetics')


def col(v, u, z, y0, y1, c, e=False):
    for y in range(y0, y1 + 1):
        v.put(u, y, z, c, e)


def tube(g, path, r0, r1, colf, steps=80):
    """Stamp circles along a polyline path (u,z) into grid g with radius r0->r1."""
    pts = []
    for i in range(len(path) - 1):
        for k in range(steps):
            t = k / steps
            pts.append((path[i][0] + (path[i + 1][0] - path[i][0]) * t,
                        path[i][1] + (path[i + 1][1] - path[i][1]) * t))
    pts.append(path[-1])
    n = len(pts)
    for i, (cu, cz) in enumerate(pts):
        t = i / (n - 1)
        r = r0 + (r1 - r0) * t
        R = int(r + 2)
        for du in range(-R, R + 1):
            for dz in range(-R, R + 1):
                if du * du + dz * dz <= r * r + 0.3:
                    g[(round(cu + du), round(cz + dz))] = (colf(t, du, dz, r, i), t)
    return g


# ---------------------------------------------------------------- h2
def h2():
    """심층암 뿔투구: cracked deepslate helm + asymmetric bone horns, shadowed T-visor."""
    v = V(); rnd = random.Random(3)
    cx, rx = 20, 15
    DS = ['#62626e', '#50505c', '#42424e', '#2e2d38']
    shell = {}
    for u in range(cx - rx, cx + rx + 1):
        for z in range(1, 34):
            du = (u - cx) / rx
            if z >= 14:
                if du * du + ((z - 14) / 19) ** 2 > 1: continue
            else:  # cheek guards curve in toward the jaw
                if abs(u - cx) > rx - (14 - z) * 0.35: continue
            shell[(u, z)] = True

    def yf(u, z):
        du = (u - cx) / rx
        b = max(0, 1 - du * du) ** 0.6
        if z > 20: b *= max(0, 1 - ((z - 20) / 15) ** 2) ** 0.5
        return -round(4 * b)
    for (u, z) in shell:
        row = z // 3; off = 2 if row % 2 else 0
        mort = (z % 3 == 0) or ((u + off) % 5 == 0)
        k = 3 if mort else rnd.choice((0, 1, 1, 1, 2))
        if u - cx < -rx * 0.55 and not mort: k = min(2, k + 1)
        if u - cx > rx * 0.2 and z > 24 and not mort and k > 0: k -= 1
        col(v, u, z, yf(u, z), 4, DS[k])
    # T-visor: dark interior behind eye slit + mouth gap
    for (u, z) in list(shell):
        a = abs(u - cx)
        slit = 12 <= z <= 15 and a <= 11
        gap = 2 <= z < 12 and 2 <= a <= 8
        if slit or gap:
            for y in range(yf(u, z), 5): v.v.pop((u, y, z), None)
            c = '#0e0c14' if (slit and z in (13, 14)) or (gap and a <= 6) else '#1a1822'
            v.put(u, 5, z, c)
    # brow ridge (heavy, protruding) casting the eye shadow
    for u in range(cx - 13, cx + 14):
        for z in (16, 17):
            c = '#74747f' if z == 17 else '#585864'
            if (u - cx) % 6 == 0: c = '#3a3a46'
            col(v, u, z, yf(u, z) - 1, yf(u, z), c)
    # nose guard
    for z in range(3, 16):
        col(v, cx, z, -6, -4, '#62626e'); col(v, cx + 1, z, -6, -4, '#454552')
    v.box(cx, -6, 3, cx + 1, -6, 3, '#74747f')
    # bottom rim band
    for (u, z) in shell:
        if (u, z - 1) not in shell and not (2 <= abs(u - cx) <= 8):
            col(v, u, z, yf(u, z) - 1, yf(u, z), '#2a2934')
    # cracks: dark fissures with a pale chipped edge
    cracks = [[(9, 31), (12, 27), (11, 23), (14, 20)],
              [(29, 30), (27, 26), (30, 21), (28, 18)],
              [(7, 11), (9, 7), (8, 3)],
              [(22, 33), (23, 29)]]
    for path in cracks:
        for a, b in zip(path, path[1:]):
            for (u, z) in segpts(a, b):
                if (u, z) in shell and not (12 <= z <= 15 and abs(u - cx) <= 11):
                    v.put(u, yf(u, z), z, '#121018')
                    if (u + 1, z) in shell: v.put(u + 1, yf(u + 1, z), z, '#8a8a96')
                    if (u - 1, z) in shell: v.put(u - 1, yf(u - 1, z), z, '#1e1c26')
    # bone horns (asymmetric: left long and curled, right snapped short)
    BONE = ['#f2e8d0', '#ddd0b2', '#c2b292', '#9c8c70']

    def bonec(t, du, dz, r, i):
        k = 1
        if du < -r * 0.35 or dz < -r * 0.45: k = 2
        if du > r * 0.3 and dz > 0: k = 0
        if i % 14 < 2 and t < 0.85: k = min(3, k + 1)
        return BONE[k]
    gL = tube({}, [(9, 25), (2, 29), (-4, 36), (-6, 44), (-3, 51)], 4.3, 0.8, bonec)
    gR = tube({}, [(31, 25), (37, 29), (40, 35)], 4.0, 3.0, bonec)
    for g in (gL, gR):
        for (u, z), (c, t) in g.items():
            if (u, z) in shell and t < 0.25: continue
            col(v, u, z, -3, 1, c)
    # snapped end of the right horn: exposed marrow + jagged lip + chips
    for (u, z) in segpts((37, 37), (43, 35)):
        v.put(u, -3, z, '#b8a888'); v.put(u, -3, z + 1, '#8a7a60')
    for (u, z) in [(37, 39), (39, 38), (41, 39), (43, 37)]:
        col(v, u, z, -3, 0, BONE[0])
    for (u, z) in [(46, 42), (44, 45)]:
        v.put(u, -3, z, BONE[1])
    return v

# ---------------------------------------------------------------- h5
def h5():
    """들꽃 새싹 화관: braided vine ring with dandelions, poppies, daisies, sprouts."""
    v = V(); rnd = random.Random(8)
    R = 12; C = 14
    VINE = ['#a6cc7e', '#86b066', '#6a9454', '#557a46']
    for a in range(0, 360, 3):
        t = math.radians(a)
        for dr in (-1, 0):
            x = C + (R + dr) * math.cos(t); y = C + (R + dr) * math.sin(t)
            for z in (0, 1, 2):
                k = (a // 9 + z) % 4
                v.put(x, y, z + (1 if (a // 18) % 2 else 0) * 0, VINE[k])
    # little leaves sticking out of the braid
    for a in range(10, 360, 30):
        t = math.radians(a)
        x = C + (R + 1) * math.cos(t); y = C + (R + 1) * math.sin(t)
        v.put(x, y, 3, '#9cc874'); v.put(x + math.cos(t), y + math.sin(t), 4, '#b8dc8c')

    def flower(x, y, z, kind):
        x = round(x); y = round(y)
        if kind == 'dand':  # dandelion: chunky yellow puff
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if abs(dx) + abs(dz) <= 3:
                        c = '#f6d86a' if (dx + dz) % 2 else '#eec450'
                        if dz >= 1 and dx <= 0: c = '#fbe88c'
                        if dz <= -2 or dx >= 2: c = '#d8a63c'
                        v.box(x + dx, y - 1, z + dz, x + dx, y, z + dz, c)
            v.put(x, y - 2, z, '#fff0a8')
        elif kind == 'poppy':
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if abs(dx) + abs(dz) <= 3 and not (abs(dx) == 2 and abs(dz) == 2):
                        c = '#e8786a' if (dx * dz) % 2 else '#d9604f'
                        if dz >= 1: c = '#f29484'
                        v.box(x + dx, y - 1, z + dz, x + dx, y, z + dz, c)
            v.put(x, y - 2, z, '#3a2a34'); v.put(x, y - 2, z + 1, '#4a3644')
        elif kind == 'daisy':
            for (dx, dz) in [(0, 1), (1, 0), (0, -1), (-1, 0), (0, 2), (2, 0), (0, -2), (-2, 0)]:
                v.put(x + dx, y, z + dz, '#fbf4e6' if dz >= 0 else '#e6dccc')
            v.put(x, y - 1, z, '#f2c454')
        elif kind == 'sprout':
            v.box(x, y, z - 1, x, y, z + 2, '#7aa65a')
            v.put(x - 1, y, z + 3, '#a6d27e'); v.put(x - 2, y, z + 3, '#bce094'); v.put(x - 2, y, z + 4, '#bce094')
            v.put(x + 1, y, z + 3, '#8cbc6a'); v.put(x + 2, y, z + 4, '#a6d27e')
    plan = [(270, 'poppy', 4), (235, 'dand', 4), (305, 'dand', 4), (205, 'daisy', 4), (335, 'daisy', 4),
            (250, 'sprout', 3), (290, 'sprout', 3), (180, 'poppy', 4), (0, 'poppy', 4),
            (150, 'dand', 4), (30, 'dand', 4), (110, 'daisy', 4), (70, 'daisy', 4), (90, 'sprout', 3)]
    for a, k, z in plan:
        t = math.radians(a)
        flower(C + (R + 1) * math.cos(t), C + (R + 1) * math.sin(t), z, k)
    # one falling petal (poppy) and a drifting dandelion seed
    v.box(5, -4, -3, 6, -4, -3, '#f29484'); v.put(6, -4, -4, '#d9604f')
    v.put(23, -4, 14, '#fff6d8'); v.put(23, -4, 13, '#e8dcc0')
    return v


# ---------------------------------------------------------------- h6
def h6():
    """연잎 개구리 후드: round pastel frog hood, big bouncy eyes, lily-pad cap."""
    v = V()
    cx = 22
    G = ['#bfe6a0', '#a2d488', '#86bc72', '#6a9c5e']
    hood = {}
    for u in range(cx - 20, cx + 21):
        for z in range(0, 38):
            du = u - cx
            if z >= 17:
                if du * du + (z - 17) ** 2 > 19.5 ** 2: continue
            else:
                if abs(du) > 19.5 + (17 - z) * 0.08: continue
            hood[(u, z)] = True
    fo = lambda u, z: ((u - cx) / 10.5) ** 2 + ((z - 11) / 9.5) ** 2

    def yf(u, z):
        du = (u - cx) / 20
        b = max(0, 1 - du * du) ** 0.5
        if z > 24: b *= max(0, 1 - ((z - 24) / 14) ** 2) ** 0.5
        return -round(5 * b)
    for (u, z) in hood:
        d = fo(u, z)
        if d <= 1:
            c = '#456a48' if d > 0.6 else '#38563c'
            v.put(u, yf(u, z) + 2, z, c)
            continue
        c = G[1]
        if u - cx < -11: c = G[2]
        if u - cx < -17: c = G[3]
        if u - cx > 4 and z > 22: c = G[0]
        if z < 2: c = G[2]
        rim = d < 1.45
        if rim: c = '#eef2c8' if (u - cx) > -6 else '#d8e2b0'  # creamy belly lining
        col(v, u, z, yf(u, z), 5, c)
    # freckle spots
    for (u, z) in [(cx - 14, 26), (cx - 13, 26), (cx + 13, 22), (cx + 14, 23), (cx - 8, 30), (cx + 6, 31)]:
        v.put(u, yf(u, z) - 1, z, G[3] if u < cx else G[2])
    # cheek blush on the hood
    for (u, z) in [(cx - 15, 12), (cx - 14, 12), (cx + 14, 12), (cx + 15, 12)]:
        v.put(u, yf(u, z) - 1, z, '#f4b0a0')
    # lily-pad cap lying flat on the crown (notch toward the viewer's right) + lotus bud
    pc, pz, py = cx, 42, 3
    for u in range(pc - 13, pc + 14):
        for y in range(py - 13, py + 14):
            r = math.hypot(u - pc, y - py)
            a = math.degrees(math.atan2(-(y - py), u - pc)) % 360
            if r <= 12.5 and not (325 <= a or a <= 5) or r <= 1:
                c = '#4f8e5a' if r < 11.6 else '#3a6e4a'
                if r < 11.6 and any(abs(a - k) < 4 for k in (60, 130, 200, 270)): c = '#6aaa6e'
                v.put(u, y, pz, c)
    v.box(pc - 1, py - 1, 35, pc, py, pz - 1, '#4a8450')  # short stem into the hood
    for (u, y, z, c) in [(pc - 3, py, pz + 1, '#f2b8c2'), (pc - 2, py, pz + 1, '#e8a6b4'), (pc - 3, py, pz + 2, '#f6c6cc'),
                         (pc - 2, py, pz + 2, '#fbdfe2'), (pc - 4, py, pz + 1, '#e09cac'), (pc - 3, py, pz + 3, '#fbe6e8'),
                         (pc - 2, py + 1, pz + 1, '#e8a6b4'), (pc - 3, py + 1, pz + 1, '#e8a6b4')]:
        v.put(u, y, z, c)
    # big frog eyes bulging above the silhouette
    for ex in (cx - 11, cx + 11):
        ez = 34
        for du in range(-8, 9):
            for dz in range(-8, 9):
                r = math.hypot(du, dz)
                if r <= 7.6:
                    yb = -round(3 * math.sqrt(max(0, 1 - (r / 8) ** 2)))
                    c = G[1]
                    if du < -3 or dz < -4: c = G[2]
                    if du > 2 and dz > 3: c = G[0]
                    col(v, ex + du, ez + dz, yb - 3, 1, c)
                if r <= 5.3:
                    c = '#fbf8ec' if du + dz < 5 else '#e8e2d2'
                    v.put(ex + du, -7, ez + dz, c)
        v.box(ex - 1, -8, ez - 3, ex + 2, -8, ez + 1, '#24222e')
        v.put(ex + 1, -9, ez, '#ffffff'); v.put(ex + 2, -9, ez, '#ffffff'); v.put(ex + 1, -9, ez - 1, '#ffffff')
    # little frog smile above the face opening
    for (u, z) in [(cx - 3, 22), (cx - 2, 21), (cx - 1, 21), (cx, 21), (cx + 1, 21), (cx + 2, 21), (cx + 3, 22)]:
        v.put(u, yf(u, z) - 1, z, '#5a8a52')
    return v

# ---------------------------------------------------------------- f1
def f1():
    """스컬크 천 안대: dark sculk-cloth patch over one eye, knotted strap with tails."""
    v = V()
    # strap (slight smile curve)
    for u in range(0, 44):
        z = 12 + round(((u - 20) / 22) ** 2 * 2)
        for dz in (0, 1):
            c = '#1a2a34' if dz else '#132028'
            v.box(u, 0, z + dz, u, 1, z + dz, c)
    # patch: rounded shield
    pc, pz = 13, 11
    for u in range(pc - 8, pc + 9):
        for z in range(pz - 9, pz + 8):
            du = (u - pc) / 8.0; dz = (z - pz) / 7.0
            if dz < 0: dz = (z - pz) / 9.0
            d = du * du + dz * dz
            if d <= 1:
                c = '#1c3240'
                if d > 0.72: c = '#0f4c50'  # stitched teal border
                elif (u + z) % 4 == 0: c = '#22394a'  # cloth weave
                if d > 0.72 and (u + z) % 3 == 0: c = '#1a6a6a'
                yb = -round(2.5 * (1 - d) ** 0.5)
                v.box(u, yb - 1, z, u, 1, z, c)
    # sculk 'eye' sigil (tiny glow)
    for (u, z) in [(12, 11), (13, 11), (14, 11), (13, 12), (13, 10)]:
        v.put(u, -4, z, '#3ef0e0' if (u, z) == (13, 11) else '#1fa8a0', (u, z) == (13, 11) or True)
    v.put(11, -3, 13, '#0a1418'); v.put(15, -3, 13, '#0a1418')
    # knot at right end
    kx, kz = 40, 13
    v.box(kx - 1, -2, kz - 1, kx + 2, 2, kz + 2, '#1c3240')
    v.box(kx, -3, kz, kx + 1, -3, kz + 1, '#2a4a5a')
    # two hanging tails swaying
    for path, w in (([(kx, kz - 2), (kx - 2, kz - 9), (kx, kz - 16)], 1),
                    ([(kx + 2, kz - 2), (kx + 6, kz - 8), (kx + 5, kz - 13)], 1)):
        for a, b in zip(path, path[1:]):
            for (u, z) in segpts(a, b):
                for dw in range(w + 1):
                    v.put(u + dw, -1, z, '#1a2c38' if dw else '#132028')
        eu, ez = path[-1]
        # frayed tips
        v.put(eu, -1, ez - 1, '#0f4c50'); v.put(eu + 1, -1, ez - 2, '#0f4c50'); v.put(eu - 1, -1, ez - 2, '#1a6a6a')
    v.put(kx - 1, -2, kz - 17, '#3ef0e0', True)
    return v


# ---------------------------------------------------------------- f2
def f2():
    """붉은 이리 반가면: bone lower-face wolf mask with fangs and red war paint."""
    v = V()
    cx = 20
    B = ['#f2e8d2', '#ddd0b4', '#c4b496', '#a49476']
    poly = [(20, 28), (27, 26), (34, 22), (40, 16), (40, 10), (35, 5), (27, 1), (20, 0),
            (13, 1), (5, 5), (0, 10), (0, 16), (6, 22), (13, 26)]
    g = {}
    for u in range(-1, 42):
        for z in range(-1, 30):
            if pip(poly, u + .5, z + .5): g[(u, z)] = 1

    def yf(u, z):
        du = (u - cx) / 20.5
        return -round(5 * max(0, 1 - du * du))
    for (u, z) in g:
        c = B[1]
        if u - cx < -8: c = B[2]
        if u - cx < -15: c = B[3]
        if 0 < u - cx < 8 and z > 14: c = B[0]
        if (u * 7 + z * 3) % 23 == 0: c = B[2]  # bone pores
        col(v, u, z, yf(u, z), 3, c)
    # raised snout ridge
    for z in range(13, 27):
        col(v, cx, z, -7, -6, B[0]); col(v, cx + 1, z, -7, -6, B[1]); col(v, cx - 1, z, -7, -6, B[2])
    # wolf nose pad: wide on top, tapering down
    for i, w in enumerate((3, 3, 2, 1)):
        for d in range(-w, w + 1):
            v.box(cx + d, -9, 26 - i, cx + d, -7, 26 - i, '#3a2c34' if i or d < 1 else '#5a4652')
    v.put(cx + 1, -10, 26, '#6e5a64')
    # mouth: dark curved slit
    mouth = {}
    for u in range(cx - 12, cx + 13):
        z = 9 + round(((u - cx) / 12) ** 2 * 4)
        mouth[u] = z
        v.put(u, yf(u, z) - 1, z, '#2a1e26'); v.put(u, yf(u, z) - 1, z - 1, '#3a2a30')

    def fang(u, ztop, ln, w):
        for i in range(ln):
            ww = max(0, w - (i * (w + 1)) // ln)
            for d in range(-ww, ww + 1):
                c = '#fbf6ea' if d <= 0 else '#d8ccb0'
                if i == ln - 1: c = '#fffdf6'
                v.box(u + d, yf(u + d, 0) - 2, ztop - i, u + d, yf(u + d, 0), ztop - i, c)
    for u in (cx - 8, cx + 8):  # long canines poking below the mask
        fang(u, mouth[u] + 1, 13, 1)
    for u in (cx - 4, cx - 2, cx + 2, cx + 4):
        fang(u, mouth[u], 3, 0)
    # red war paint: three claw stripes on left cheek, one bold slash right, stripe down snout
    RED = '#b8383c'; RED2 = '#962a32'
    for k in range(3):
        for (u, z) in segpts((3 + k * 3, 19 - k), (7 + k * 3, 12 - k)):
            if (u, z) in g: v.put(u, yf(u, z) - 1, z, RED if k != 1 else RED2)
    for (u, z) in segpts((31, 20), (36, 13)):
        for w in (0, 1):
            if (u + w, z) in g: v.put(u + w, yf(u + w, z) - 1, z, RED if w == 0 else RED2)
    for z in range(14, 22): v.put(cx, -8, z, RED)
    # leather straps + brass buckles
    for u in list(range(-7, 1)) + list(range(40, 48)):
        for z in (13, 14):
            col(v, u, z, 1, 2, '#6a4232' if z == 14 else '#523224')
    v.box(-8, 0, 12, -7, 2, 15, '#c99a4a'); v.box(47, 0, 12, 48, 2, 15, '#c99a4a')
    return v

# ---------------------------------------------------------------- mannequin head (shared by f3/f4)
def head(v, base, dark, light, N=24, seed=2):
    rnd = random.Random(seed)
    for x in range(N):
        for y in range(N):
            for z in range(N):
                if x in (0, N - 1) or y in (0, N - 1) or z in (0, N - 1):
                    r = rnd.random()
                    c = base if r < 0.84 else (dark if r < 0.94 else light)
                    v.put(x, y, z, c)


def f3():
    """엔더의 눈빛: ender-purple glowing irises on a night-toned mannequin head."""
    v = V()
    head(v, '#8a7c98', '#80728e', '#9686a4', seed=6)
    # dark hair cap + fringe so it reads as a player head, not a mob
    for x in range(24):
        for y in range(24): v.put(x, y, 23, '#2e2840' if (x + y) % 5 else '#3a3350')
        for z in range(17, 23):
            edge = 20 - (2 if x % 6 in (2, 3) else 0) - (1 if x % 6 in (1, 4) else 0)
            if z >= edge: v.put(x, 0, z, '#2e2840' if z < 22 else '#3a3350')
    for y in range(24):
        for z in range(15, 23): v.put(23, y, z, '#2e2840')
    # dark sockets + glowing violet iris (2x3) + bright core + shine streaks
    for ex in (5, 15):
        v.box(ex, -1, 10, ex + 3, -1, 14, '#2a2234')
        v.box(ex + 1, -2, 10, ex + 2, -2, 13, '#a456ec', True)
        v.put(ex + 1, -2, 13, '#fbeeff', True); v.put(ex + 2, -2, 12, '#e0b8ff', True)
        v.put(ex + 1, -2, 10, '#7a3cc4', True)
    for (x, z) in [(3, 12), (2, 12), (20, 12), (21, 12)]:
        v.put(x, -2, z, '#c890ff', True)
    # faint ender motes rising from the eyes
    for (x, z, c) in [(-2, 15, '#b070f0'), (-4, 18, '#9a58e0'), (25, 16, '#b070f0'), (27, 20, '#9a58e0'),
                      (26, 13, '#d8b0ff'), (-3, 11, '#d8b0ff')]:
        v.put(x, -2, z, c, True)
    v.box(10, -1, 5, 13, -1, 5, '#6a5a72')
    return v


def f4():
    """살구빛 홍조: warm apricot 2x1 blush dots on a cream head."""
    v = V()
    head(v, '#f2dcc4', '#e6ccb0', '#f8e6d2', seed=4)
    # hair fringe for a cute read
    for x in range(24):
        for z in range(18, 24):
            if z >= 22 - (1 if x % 5 in (0, 1) else 0) * 2 - (x % 7 == 3) * 3: v.put(x, 0, z, '#8a6450' if z < 23 else '#9c7460')
    for x in range(24):
        v.put(x, 0, 23, '#9c7460')
        for y in range(24): v.put(x, y, 23, '#8a6450')
    # eyes (dark, with shine)
    for ex in (5, 16):
        v.box(ex, -1, 11, ex + 2, -1, 14, '#3a2c34')
        v.put(ex + 2, -1, 14, '#ffffff'); v.put(ex + 2, -1, 13, '#5a4450')
    # blush: 2x1 game-pixel dots (here 4x2 voxels = 2x1 at skin scale)
    for bx in (2, 17):
        v.box(bx, -1, 8, bx + 4, -1, 9, '#f4a088')
        v.put(bx + 1, -1, 9, '#ffc2ac'); v.put(bx + 4, -1, 8, '#e88a78')
    # tiny smile
    v.put(11, -1, 6, '#9c5a50'); v.put(12, -1, 6, '#9c5a50'); v.put(10, -1, 7, '#9c5a50'); v.put(13, -1, 7, '#9c5a50')
    # warm sparkle
    v.put(26, -2, 11, '#ffd0b8', True); v.put(-3, -2, 12, '#ffd0b8', True)
    return v


# ---------------------------------------------------------------- f6
def f6():
    """둥근 황동 안경: round brass frames, pale lenses with one reflection line."""
    v = V()
    BR = ['#f0cc7a', '#d6a84e', '#b08038', '#7e5a28']
    centers = [(10, 12), (32, 12)]
    for (cx, cz) in centers:
        for u in range(cx - 10, cx + 11):
            for z in range(cz - 10, cz + 11):
                r = math.hypot(u - cx + 0.5, z - cz + 0.5)
                if 7.2 <= r <= 9.4:
                    a = math.atan2(z - cz, u - cx)
                    k = 1
                    if math.sin(a + 0.6) > 0.55: k = 0
                    if math.sin(a + 0.6) < -0.55: k = 2
                    if r > 8.6 and k == 2: k = 3
                    v.box(u, 0, z, u, 1, z, BR[k])
                elif r < 7.2:
                    c = '#cfe6e8'
                    if (u - cx) - (z - cz) in (-3, -2) and -5 < (u - cx) < 4: c = '#ffffff'
                    elif (u - cx) - (z - cz) == 4 and -1 < (u - cx) < 5: c = '#eef8f8'
                    elif r > 5.6: c = '#b8d4da'
                    v.put(u, 1, z, c)
    # bridge (arched)
    for u in range(19, 24):
        z = 15 + (1 if 20 <= u <= 22 else 0)
        v.box(u, 0, z, u, 1, z, BR[1]); v.put(u, 0, z + 1, BR[0])
    # rivets
    v.box(0, -1, 13, 1, -1, 14, BR[0]); v.box(41, -1, 13, 42, -1, 14, BR[0])
    # temple arms going back with ear hooks
    for x0 in (0, 42):
        for y in range(0, 24):
            v.put(x0, y, 14, BR[2] if y % 6 else BR[1])
        for i, z in enumerate((13, 12, 11, 10)):
            v.put(x0, 24 + i // 2, z, BR[2])
    return v


MODELS = {'h2': (h2, 'front'), 'h5': (h5, 'front'), 'h6': (h6, 'front'),
          'f1': (f1, 'front'), 'f2': (f2, 'front'), 'f3': (f3, 'front'),
          'f4': (f4, 'front'), 'f6': (f6, 'front')}


def main():
    os.makedirs(OUT, exist_ok=True)
    cells = []
    for k, (fn, mode) in MODELS.items():
        m = fn()
        Wc, Hc = 360, 360
        if mode == 'front':
            # largest voxel size (scale 2, same 2px outline as the reference set) that fits the cell
            for S in (8, 7, 6, 5, 4, 3):
                im = m.render_front(scale=2, S=S, D=max(1, round(S / 3)))
                if im.width <= Wc - 16 and im.height <= Hc - 16: break
        else:
            im = m.render(scale=2)
        s = min((Wc - 16) / im.width, (Hc - 16) / im.height, 1.0)
        if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        c = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
        c.paste(im, ((Wc - im.width) // 2, (Hc - im.height) // 2), im)
        c.save(os.path.join(OUT, f'{k}.png'))
        cells.append(c)
        print(k, im.size, 'scale', round(s, 2))
    sh = Image.new('RGBA', (360 * 4, 360 * 2), (28, 30, 42, 255))
    for i, c in enumerate(cells):
        sh.paste(c, ((i % 4) * 360, (i // 4) * 360), c)
    sh.save(os.path.join(OUT, 'sheet_headface.png'))


if __name__ == '__main__':
    main()
