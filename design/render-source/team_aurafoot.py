# team aurafoot: aura (a2,a3,a5,a6) + footstep (p1..p6) cosmetics
import math, random, os
from eng import V
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cosmetics')

# ---------- helpers ----------
def facing(v, cx, cy, cz, grid, e_map=None):
    """2D sprite facing the iso camera. grid: list of strings top->bottom, char->(color,emissive) via e_map."""
    h = len(grid)
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in e_map:
                col, e = e_map[ch]
                u = c - len(row) // 2
                v.put(cx + u, cy - u, cz + (h - 1 - r), col, e)

def ground(v, cx, cy, rx, ry, tops, side, under, seed=1, thick=3):
    """irregular elliptical patch; top at z=0. returns set of (x,y) cells."""
    r = random.Random(seed)
    cells = set()
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            d = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2
            if d < 1 - r.random() * 0.22:
                cells.add((x, y))
    for (x, y) in cells:
        edge = any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for z in range(-thick + 1, 1):
            if z == 0:
                c = r.choice(tops)
            elif z == -1:
                c = side
            else:
                c = under
            if z == 0 and edge and r.random() < 0.35:
                continue  # ragged rim
            v.put(x, y, z, c)
    return cells

BOOT = ["XX.XXX.",
        "XX.XXXX",
        "XX.XXX."]

def stamp(v, x0, y0, col, shape=None, sink=True, e=False, z=0, edge=None):
    """footprint: sink=True removes top voxel and recolours the one below."""
    shape = shape or BOOT
    pts = []
    for yy, row in enumerate(shape):
        for xx, ch in enumerate(row):
            if ch != '.':
                pts.append((x0 + xx, y0 + yy))
    for (x, y) in pts:
        if sink:  # paint the top layer (a 1-deep hole would be hidden by the iso walls)
            isedge = edge and any((x + a, y + b) not in pts for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if (x, y, z) in v.v: v.put(x, y, z, edge if isedge else col, e)
        else:
            v.put(x, y, z + 1, col, e)
    return pts

def fit(im, W=360, H=360, m=20):
    s = min((W - m) / im.width, (H - m) / im.height, 2.0)
    im2 = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.NEAREST)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.paste(im2, ((W - im2.width) // 2, (H - im2.height) // 2), im2)
    return c

# ---------- shared ----------
def disc_ring(Ru, aspect=1.6):
    """1-cell rim of a screen-round circle in the camera-facing (u,w) grid."""
    Rw = Ru * aspect
    inside = lambda u, w: (u / (Ru + .5)) ** 2 + (w / (Rw + .5)) ** 2 <= 1
    out = []
    for u in range(-Ru - 1, Ru + 2):
        for w in range(-int(Rw) - 2, int(Rw) + 3):
            if inside(u, w) and any(not inside(u + a, w + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.append((u, w))
    return out

def fput(v, cx, cy, cz, u, w, c, e=False):
    v.put(cx + u, cy - u, cz + w, c, e)

# ---------- auras ----------
def a2():
    """공허의 그림자불: purple-black pixel flames at the feet and shoulders"""
    v = V(); r = random.Random(7)
    cx, cy = 13, 13
    # smouldering void ring
    for a in range(0, 360, 2):
        t = math.radians(a)
        for rr in (9.5, 10.5, 11.5):
            if r.random() < 0.85:
                v.put(cx + rr * math.cos(t), cy + rr * math.sin(t), 0,
                      '#2a1a3e' if rr == 10.5 else r.choice(['#160f1f', '#1d1428']))
    def flame(fx, fy, z0, h, rb, ph, lean=(0.5, -0.5)):
        for z in range(h):
            f = z / h
            rad = rb * (1 - f) ** 0.9 + 0.3
            sway = math.sin(z * 0.9 + ph) * 0.8 * f
            ox = lean[0] * f * 2 + sway; oy = lean[1] * f * 2 - sway * 0.4
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    d = math.hypot(dx - ox, dy - oy)
                    if d <= rad:
                        rim = d > rad - 0.9
                        if f < 0.2: c = '#130b1c'
                        elif f < 0.42: c = '#26143c' if rim else '#3a1e5c'
                        elif f < 0.68: c = '#45237a' if rim else '#6534a4'
                        else: c = '#7446bc' if rim else '#9a6adc'
                        v.put(fx + dx, fy + dy, z0 + z, c)
        # flickering tip + a detached lick
        tx = fx + lean[0] * 2 + math.sin(h * 0.9 + ph) * 0.8
        ty = fy + lean[1] * 2
        v.put(tx, ty, z0 + h, '#d4b0ff', True)
        v.put(tx + lean[0] * 2, ty + lean[1] * 2, z0 + h + 2, '#8e5ad0')
    ring = [(10, 9), (55, 6), (100, 11), (150, 7), (195, 10), (240, 6), (285, 12), (330, 7)]
    for a, h in ring:
        t = math.radians(a)
        flame(round(cx + 10.5 * math.cos(t)), round(cy + 10.5 * math.sin(t)), 1, h, 1.6, a * 0.07)
        # small side tongue
        t2 = math.radians(a + 20)
        flame(round(cx + 10.5 * math.cos(t2)), round(cy + 10.5 * math.sin(t2)), 1, max(3, h // 2), 1.0, a)
    # shoulder wisps (left / right of the player)
    for s in (-1, 1):
        flame(cx + s * 5, cy - s * 5, 17, 6, 1.1, s * 2)
    # rising void motes & ash
    for k in range(12):
        t = r.random() * 6.28; rr = r.uniform(6, 12)
        e = k % 3 == 0
        v.put(cx + rr * math.cos(t), cy + rr * math.sin(t), r.randint(8, 22), '#c9a2ff' if e else '#251834', e)
    return v

def a3():
    """고대 사냥꾼의 성좌: 12 gold rune shards orbiting in a ring behind the back"""
    v = V(); r = random.Random(3)
    cx, cy, cz = 12, 12, 16
    Ru = 9; Rw = Ru * 1.6
    pal = {'A': ('#ffe08a', False), 'B': ('#dca23a', False), 'b': ('#94602a', False),
           'R': ('#fff7cc', True), 'd': ('#6a4524', False)}
    shards = [[".A.", "ABb", "BRb", "Bbb", ".b."],
              [".A.", "ABb", "ARb", ".b."],
              ["..A", ".AB", "ARb", "Bb.", "b.."]]
    pos = []
    for k in range(12):
        t = 2 * math.pi * k / 12 + math.pi / 2
        pos.append((round(Ru * math.cos(t)), round(Rw * math.sin(t))))
    # constellation: {12/5} star, dotted
    for k in range(12):
        (u0, w0), (u1, w1) = pos[k], pos[(k + 5) % 12]
        n = int(max(abs(u1 - u0) * 1.6, abs(w1 - w0)))
        for i in range(3, n - 2, 3):
            f = i / n
            fput(v, cx, cy, cz, round(u0 + (u1 - u0) * f), round(w0 + (w1 - w0) * f), '#5a3e22')
    # orbit track (thin, dim) between shards
    for (u, w) in disc_ring(Ru + 0):
        if min(abs(u - pu) + abs(w - pw) for pu, pw in pos) > 2:
            fput(v, cx, cy, cz, u, w, '#7c5a2e')
    # rune shards (drawn last, on top)
    for k, (u, w) in enumerate(pos):
        g = shards[k % 3]
        for rr, row in enumerate(g):
            for cc, ch in enumerate(row):
                if ch in pal:
                    col, e = pal[ch]
                    fput(v, cx, cy, cz, u + cc - len(row) // 2, w + len(g) // 2 - rr, col, e)
    # hunter's sigil core: small arrowhead / eye rune
    core = ["..A..", ".bAb.", "AARAA", ".bAb.", "..A.."]
    for rr, row in enumerate(core):
        for cc, ch in enumerate(row):
            if ch in pal:
                col, e = pal[ch]
                fput(v, cx, cy, cz, cc - 2, 2 - rr, col, e and ch == 'R')
    # gold dust falling
    for k in range(9):
        u = r.randint(-Ru - 2, Ru + 2); w = r.randint(-int(Rw) - 3, int(Rw))
        fput(v, cx, cy, cz, u, w, '#ffe9a6', k % 2 == 0)
    return v

def tuft(v, x, y, c1, c2):
    v.put(x, y, 0, c1); v.put(x, y, 1, c2)

def a5():
    """반딧불이 별무리: 5 yellow/mint fireflies circling slowly over a little meadow ring"""
    v = V(); r = random.Random(11)
    cx, cy = 13, 13
    # meadow ring (grass tufts + tiny flowers) anchors the aura
    for a in range(0, 360, 7):
        t = math.radians(a + r.uniform(-3, 3)); rr = 11 + r.choice((0, 0, 1))
        x, y = cx + rr * math.cos(t), cy + rr * math.sin(t)
        v.put(x, y, 0, r.choice(['#9cc48a', '#a8cc94', '#8cb880']))
        if r.random() < 0.35: v.put(x, y, 1, '#b8d8a0')
        if r.random() < 0.1: v.put(x, y, 1, r.choice(['#fff2b0', '#f8d0e0']))
    def firefly(x, y, z, glow, tip, d):
        hx, hy = d
        # glowing abdomen (back end)
        v.box(x, y, z, x + 1, y + 1, z, glow, True)
        v.put(x - hx, y - hy, z, tip, True)
        # thorax + head (dark, warm)
        for j, c in ((2, '#5a4a40'), (3, '#3a3036')):
            v.put(x + hx * j, y + hy * j, z, c); v.put(x + hx * j + (hy != 0), y + hy * j + (hx != 0), z, c)
        v.put(x + hx * 3, y + hy * 3, z + 1, '#e88a8a')  # little red cap like real fireflies
        # wings: pale, raised, spread sideways
        sx, sy = (hy != 0), (hx != 0)
        for s in (-1, 2):
            v.put(x + hx * 2 + sx * s, y + hy * 2 + sy * s, z + 1, '#f2ecf8')
            v.put(x + hx * 1 + sx * s, y + hy * 1 + sy * s, z + 1, '#ddd2ee')
    cols = [('#ffe070', '#fff6c8'), ('#9cecc8', '#e4fff2'), ('#ffd060', '#fff2b8'),
            ('#9ae4c4', '#defff0'), ('#fff09a', '#ffffe0')]
    path = [(20, 5), (92, 10), (164, 15), (236, 8), (308, 13)]
    for i, (a, z) in enumerate(path):
        t = math.radians(a)
        rr = 9 + (i % 2) * 2
        x = round(cx + rr * math.cos(t)); y = round(cy + rr * math.sin(t))
        tang = (-math.sin(t), math.cos(t))
        d = (1, 0) if abs(tang[0]) > abs(tang[1]) else (0, 1)
        if (tang[0] if d == (1, 0) else tang[1]) < 0: d = (-d[0], -d[1])
        firefly(x, y, z, cols[i][0], cols[i][1], d)
        # fading dotted trail behind
        for j in (2, 4, 6, 8):
            ta = math.radians(a - j * 6)
            c = {2: '#fff0a8', 4: '#efe4b4', 6: '#d8dcc4', 8: '#c0c8c8'}[j]
            v.put(cx + rr * math.cos(ta), cy + rr * math.sin(ta), max(1, z - j * 0.35), c)
    for k in range(7):
        t = r.random() * 6.28; rr = r.uniform(3, 11)
        v.put(cx + rr * math.cos(t), cy + rr * math.sin(t), r.randint(3, 18), r.choice(['#fff8d8', '#d8fff0']))
    return v

def a6():
    """무지갯빛 비눗방울: rising bubbles drawn as iridescent rims + white highlight (no alpha)"""
    v = V(); r = random.Random(5)
    cx, cy = 13, 13
    iri = ['#ffc0d4', '#ffd2b4', '#fff0b0', '#c6f0d4', '#b8dcff', '#d4c4ff']
    def bubble(bx, by, bz, R, pop=False):
        for (u, w) in disc_ring(R):
            ang = (math.atan2(w / 1.6, u) + math.pi * 1.25) % (2 * math.pi)
            c = iri[int(ang / (2 * math.pi) * 6) % 6]
            if pop and r.random() < 0.45: continue
            fput(v, bx, by, bz, u, w, c)
        if pop:
            for (u, w) in [(0, round(R * 1.6) + 2), (R + 2, 0), (-R - 2, 1), (R, -round(R * 1.6) - 1)]:
                fput(v, bx, by, bz, u, w, '#ffffff', True)
            return
        # glossy highlight arc (upper-left) + small glint (lower-right)
        k = max(1, R - 1)
        arc = [(-k, 1), (-k, 2), (-k + 1, round(k * 1.6) - 1)] if R >= 3 else [(-1, 1)]
        if R >= 4: arc += [(-k + 1, round(k * 1.6)), (-k, 3)]
        for (u, w) in arc:
            fput(v, bx, by, bz, u, w, '#ffffff', True)
        if R >= 3: fput(v, bx, by, bz, k - 1, -round(k * 1.6) + 1, '#e8f4ff')
    bubble(cx - 4, cy + 4, 7, 5)
    bubble(cx + 6, cy - 3, 13, 3)
    bubble(cx - 2, cy - 7, 20, 2)
    bubble(cx + 5, cy + 7, 4, 2)
    bubble(cx - 9, cy - 3, 18, 3)
    bubble(cx + 4, cy - 9, 23, 3, pop=True)
    # foam ring on the ground
    for a in range(0, 360, 9):
        t = math.radians(a)
        v.put(cx + 11 * math.cos(t), cy + 11 * math.sin(t), 0, '#e8e4f6' if a % 27 else iri[(a // 27) % 6])
    for k in range(6):
        t = r.random() * 6.28; rr = r.uniform(4, 12)
        v.put(cx + rr * math.cos(t), cy + rr * math.sin(t), r.randint(2, 22), r.choice(iri))
    return v

# ---------- footsteps ----------
BOOT = [".XXX..XXXX.",
        "XXXX.XXXXXX",
        "XXXX.XXXXXX",
        "XXXX.XXXXXX",
        "XXXX.XXXXX.",
        ".XXX..XXX.."]
PRINTS = [(1, 3), (13, 13), (25, 3)]  # oldest -> newest, walking toward +x
GC = (18, 10.5, 19, 11.8)             # ground patch centre / radii

def patch(v, tops, side, under, seed):
    return ground(v, GC[0], GC[1], GC[2], GC[3], tops, side, under, seed)

def sink(v, x, y, c, e=False):
    if (x, y, 0) in v.v:
        v.put(x, y, 0, c, e)

def walk(v, sx, sy, steps, c_head, c_tail, hot=2, r=None):
    xx, yy = sx, sy
    for j, (dx, dy) in enumerate(steps):
        xx += dx; yy += dy
        sink(v, xx, yy, c_head if j < hot else c_tail, j < hot and c_head.startswith('#ff'))

def p1():
    """타오르는 잿불 발자국: charred prints, glowing cracks, little flames and embers"""
    v = V(); r = random.Random(21)
    patch(v, ['#3c3638', '#463e3e', '#353038', '#4a4244'], '#2a2428', '#1e1a20', 21)
    for i, (x, y) in enumerate(PRINTS):
        pts = stamp(v, x, y, '#161012')
        for (px, py) in pts:
            edge = any((px + a, py + b) not in pts for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            q = r.random()
            if i == 0:
                if q < 0.15: v.put(px, py, 0, '#3a2220')
            elif edge and q < (0.35 if i == 1 else 0.75):
                hot = i == 2 and q < 0.45
                v.put(px, py, 0, '#ff7a34' if hot else '#a8301e', hot)
            elif i == 2 and q < 0.12:
                v.put(px, py, 0, '#7a2418')
    x, y = PRINTS[-1]
    # glowing cracks around the newest print
    walk(v, x + 9, y + 2, [(0, 0), (1, 0), (1, 1), (1, 0), (1, 0), (1, -1)], '#ffb05a', '#c8482a', 3)
    walk(v, x + 4, y - 1, [(0, 0), (0, -1), (1, -1), (0, -1)], '#ffb05a', '#c8482a', 2)
    walk(v, x + 2, y + 5, [(0, 0), (0, 1), (-1, 1), (0, 1), (-1, 1)], '#ffb05a', '#c8482a', 2)
    walk(v, x - 1, y + 2, [(0, 0), (-1, 0), (-1, 1), (-1, 0)], '#ff9a4a', '#a8301e', 1)
    # cooling crack at middle print
    x2, y2 = PRINTS[1]
    walk(v, x2 + 9, y2 + 2, [(0, 0), (1, 0), (1, 1)], '#a8301e', '#6a2018', 0)
    # small flame tongues from the newest print
    for (fx, fy, h) in [(x + 6, y + 2, 5), (x + 7, y + 3, 3), (x + 1, y + 1, 3), (x + 2, y + 3, 2)]:
        for z in range(1, h + 1):
            f = z / h
            v.put(fx, fy, z, '#c83a22' if f < 0.4 else ('#f06a2e' if f < 1 else '#ffd080'), f >= 1)
            if f < 0.5: v.put(fx + 1, fy, z, '#a82e1e')
    # embers drifting up and back
    for k in range(12):
        ex = x + r.randint(-6, 8); ey = y + r.randint(-2, 6); z = r.randint(4, 16)
        c = r.choice(['#ff8a3a', '#ffc070', '#e04a28', '#b8301e', '#5a4e50'])
        v.put(ex, ey, z, c, c in ('#ffc070', '#ff8a3a') and z < 12)
    for k in range(3):
        v.put(x2 + r.randint(0, 8), y2 + r.randint(0, 4), r.randint(2, 6), '#b83a1e')
    return v

def p2():
    """심층암 균열 자국: deepslate tiles cracked under each step, stone shards and a grey dust ring"""
    v = V(); r = random.Random(31)
    cells = patch(v, ['#5a5a66', '#62626e', '#54545f'], '#3a3a46', '#2c2c38', 31)
    for (x, y) in cells:  # deepslate tile seams
        if (x % 5 == 0 or (y + (x // 5) * 2) % 5 == 0) and (x, y, 0) in v.v:
            v.put(x, y, 0, '#484852')
    for i, (x, y) in enumerate(PRINTS):
        stamp(v, x, y, '#26262f')
        L = 2 + i * 2
        rays = [(x + 9, y + 2, 1, 0), (x + 5, y - 1, 0, -1), (x + 2, y + 5, 0, 1), (x - 1, y + 2, -1, 0), (x + 8, y - 1, 1, -1)]
        for (sx, sy, dx, dy) in rays[:2 + i]:
            xx, yy = sx, sy
            for j in range(L):
                sink(v, xx, yy, '#15151c')
                xx += dx; yy += dy
                if dx and not dy and r.random() < 0.45: yy += r.choice((-1, 1))
                if dy and not dx and r.random() < 0.45: xx += r.choice((-1, 1))
    # popped-up slab shards near the newest + middle steps
    for (sx, sy, h) in [(21, 1, 2), (33, 7, 2), (27, -1, 1), (29, 11, 3), (10, 18, 1), (22, 15, 2), (19, 9, 1)]:
        for z in range(1, h + 1):
            v.put(sx, sy, z, '#80808e' if z == h else '#565664')
        v.put(sx + 1, sy, 1, '#66667a'); v.put(sx, sy + 1, 1, '#4a4a58')
    # dust ring (puffs) around the newest print
    x, y = PRINTS[-1]
    ccx, ccy = x + 4, y + 2
    for k in range(12):
        t = 2 * math.pi * k / 12 + 0.2
        px = ccx + 8.0 * math.cos(t); py = ccy + 6.0 * math.sin(t)
        n = 3 + (k * 7) % 4
        for (a, b, z, c) in [(0, 0, 1, '#a8a4ae'), (1, 0, 1, '#9a96a2'), (0, 1, 1, '#9a96a2'), (0, 0, 2, '#d2ced6'), (1, 1, 1, '#a09ca8'), (1, 0, 2, '#c4c0ca')][:n]:
            v.put(px + a, py + b, z, c)
    for k in range(7):
        v.put(ccx + r.randint(-8, 8), ccy + r.randint(-6, 6), r.randint(4, 10), r.choice(['#6e6e7c', '#8a8a96', '#c8c4cc']))
    return v

def p3():
    """스컬크 안개 발자국: dark navy sculk smoke curling from each step, tiny teal sparks"""
    v = V(); r = random.Random(41)
    cells = patch(v, ['#14222e', '#172838', '#111c26'], '#0c141c', '#081016', 41)
    for (x, y) in list(cells):
        if r.random() < 0.06 and (x, y, 0) in v.v: v.put(x, y, 0, '#1f4a56')
    for i, (x, y) in enumerate(PRINTS):
        pts = stamp(v, x, y, '#0a1a24')
        for (px, py) in pts:
            if r.random() < 0.06 + 0.1 * i:
                v.put(px, py, 0, '#38d8cc', i > 0)
    def puff(px, py, pz, s, top='#3e4e84', mid='#2c3868', low='#1f2a50'):
        for dx in range(-s, s + 1):
            for dy in range(-s, s + 1):
                for dz in range(0, s + 1):
                    if dx * dx + dy * dy + (dz * 1.5) ** 2 <= s * s + 0.6:
                        c = top if dz == s or dx * dx + dy * dy + ((dz + 1) * 1.5) ** 2 > s * s + .6 else mid
                        if dz == 0: c = low
                        v.put(px + dx, py + dy, pz + dz, c)
    x, y = PRINTS[0]; puff(x + 4, y + 2, 1, 1, '#283660', '#1e284c', '#18203e')
    x, y = PRINTS[1]; puff(x + 5, y + 2, 1, 2); puff(x + 2, y + 2, 4, 1, '#34427a', '#26305e', '#1e284c')
    x, y = PRINTS[2]
    puff(x + 6, y + 2, 1, 3); puff(x + 2, y + 3, 4, 2); puff(x - 1, y + 2, 8, 2, '#4a5a90', '#36427c', '#2a3462'); puff(x - 4, y + 1, 12, 1, '#56669c', '#3e4a84', '#303a6c')
    for (sx, sy, sz) in [(x + 10, y + 4, 4), (x + 3, y - 2, 9), (PRINTS[1][0] + 7, PRINTS[1][1] + 5, 6),
                         (x - 5, y + 5, 15), (x + 7, y - 1, 7)]:
        v.put(sx, sy, sz, '#7ff2e6', True)
    return v

PAW = ["..TT.TT..",
       ".TTT.TTT.",
       "TT.....TT",
       "TT.PPP.TT",
       "..PPPPP..",
       ".PPPPPPP.",
       ".PPPPPPP.",
       "..PPPPP.."]

def paw_cells():
    out = []
    for gy, row in enumerate(PAW):
        for gx, ch in enumerate(row):
            if ch != '.': out.append((len(PAW) - 1 - gy, gx, ch))  # toes toward +x
    return out

def p4():
    """젤리 곰발바닥: pastel pink jelly paw stamps, the newest bouncing up"""
    v = V(); r = random.Random(51)
    patch(v, ['#a8d0a0', '#b0d6a6', '#a0c898', '#b8dcac'], '#b89c7c', '#a08466', 51)
    def paw(x0, y0, z0, main, hi, dark, mode):
        cs = paw_cells()
        for (dx, dy, ch) in cs:
            X, Y = x0 + dx, y0 + dy
            if mode == 'flat': v.put(X, Y, 0, main)
            elif mode == 'stamp': v.put(X, Y, 1, main)
            else:
                v.put(X, Y, z0, dark); v.put(X, Y, z0 + 1, main)
        if mode != 'flat':
            zt = z0 + 1 if mode == 'jump' else 1
            for (dx, dy) in [(2, 3), (2, 4), (3, 3), (1, 5)]:
                v.put(x0 + dx, y0 + dy, zt, hi)
            for (dx, dy) in [(7, 3), (7, 6), (5, 1), (5, 8)]:
                v.put(x0 + dx, y0 + dy, zt, hi)
    paw(1, 4, 0, '#e4c0c8', '', '', 'flat')
    paw(12, 13, 1, '#f2a0b8', '#ffd8e4', '#d27e9a', 'stamp')
    sx, sy = 23, 4
    for (dx, dy, ch) in paw_cells():
        v.put(sx + dx, sy + dy, 0, '#88b484')
    paw(sx, sy, 5, '#ff9cb6', '#ffdce6', '#e07a9a', 'jump')
    # boing lines under the jumping paw
    for (dx, dy) in [(-1, 2), (-1, 6), (8, 2), (8, 6)]:
        v.put(sx + dx, sy + dy, 2, '#fff2f6'); v.put(sx + dx, sy + dy, 3, '#fff2f6')
    heart = [".HH.HH.", "HHHHHHH", "HHHHHHH", ".HHHHH.", "..HHH..", "...H..."]
    facing(v, 32, 2, 12, heart, {'H': ('#ff9cb8', False)})
    facing(v, 22, -3, 16, [".h.h.", "hhhhh", ".hhh.", "..h.."], {'h': ('#ffc6d6', False)})
    for (x, y, z, c, e) in [(21, 1, 10, '#fff0c8', True), (33, 13, 8, '#fff0c8', True), (18, 10, 6, '#ffd6e2', False), (30, -2, 6, '#ffffff', True)]:
        v.put(x, y, z, c, e)
    return v

def p5():
    """소리블록 음표 스텝: colourful pixel music notes pop off the toes"""
    v = V(); r = random.Random(61)
    patch(v, ['#94bc80', '#9cc488', '#8ab478', '#a4c890'], '#8a6a4a', '#74583c', 61)
    for i, (x, y) in enumerate(PRINTS):
        stamp(v, x, y, ['#6e9462', '#688e5c', '#5e8454'][i])
    x, y = PRINTS[-1]
    for a in range(0, 360, 15):  # note-block wood ring flash under the newest step
        t = math.radians(a)
        v.put(x + 4 + 7 * math.cos(t), y + 2 + 5.2 * math.sin(t), 1, '#e8c07a' if a % 30 else '#ffe6a8', a % 90 == 0)
    N8 = ["..XX.", "..X.X", "..X..", "..X..", ".XX..", "XXX..", "XX..."]
    N16 = ["..XXXXXX", "..XXXXXX", "..X....X", "..X....X", ".XX...XX", "XXX..XXX", "XX...XX."]
    notes = [
        (x + 10, y + 1, 3, N8, '#ff9e8e'),
        (x + 2, y - 6, 9, N16, '#8cd4ee'),
        (x - 7, y - 6, 15, N8, '#ffd870'),
        (x - 12, y + 1, 6, N8, '#bca8ff'),
        (x + 9, y + 8, 12, N8, '#90e6b2'),
    ]
    for (nx, ny, nz, g, c) in notes:
        facing(v, nx, ny, nz, g, {'X': (c, False)})
        u = -(len(g[0]) // 2) + 1
        v.put(nx + u, ny - u, nz + 1, '#ffffff', True)
    for k in range(6):
        v.put(x + r.randint(-10, 10), y + r.randint(-8, 6), r.randint(4, 18), r.choice(['#ffe8b0', '#e0f4ff']))
    return v

def p6():
    """구름 무지개 궤적: pastel 3-band ribbon streaming behind the heel, soft clouds"""
    v = V(); r = random.Random(71)
    patch(v, ['#a8d098', '#b4d8a4', '#9cc88c', '#bcdcac'], '#9a7a5a', '#846446', 71)
    for i, (x, y) in enumerate(PRINTS):
        stamp(v, x, y, ['#94bc88', '#88b07c', '#7ca672'][i])
    bands = ['#ffb4c6', '#ffe4a0', '#a6d8f2']  # top -> bottom
    x0, y0 = PRINTS[-1]
    for xx in range(x0 + 1, -4, -1):
        f = (x0 + 1 - xx) / (x0 + 5)
        zc = 2 + 7 * math.sin(f * math.pi * 0.85) + 1.2 * math.sin(xx * 0.45)
        yc = y0 + 4 + 6 * f + 0.8 * math.sin(xx * 0.35)
        for b, c in enumerate(bands):
            for dy in (0, 1):
                v.put(xx, yc + dy, zc + (2 - b), c)
    def cloud(cx, cy, cz, s):
        for dx in range(-s - 2, s + 3):
            for dy in range(-s - 1, s + 2):
                for dz in range(0, s + 2):
                    d = (dx / (s + 1.8)) ** 2 + (dy / (s + 0.9)) ** 2 + (dz / (s + .6)) ** 2
                    if d <= 1:
                        v.put(cx + dx, cy + dy, cz + dz, '#fbfbff' if dz >= s else ('#e6e6f4' if dz > 0 else '#d0d0e6'))
        for (a, b) in ((-s + 1, 0), (s - 1, 1), (0, -1)):
            v.put(cx + a, cy + b, cz + s + 2, '#ffffff')
    cloud(x0 + 3, y0 + 6, 1, 2)     # puff at the heel
    cloud(-2, 15, 7, 2)             # ribbon tail
    cloud(11, 12, 12, 1)
    for k in range(7):
        v.put(r.randint(2, 30), r.randint(3, 19), r.randint(5, 16), r.choice(['#fff4c0', '#ffe0ec', '#dff2ff']), k < 3)
    return v

MODELS = {
    'a2': (a2, 'iso'), 'a3': (a3, 'iso'), 'a5': (a5, 'iso'), 'a6': (a6, 'iso'),
    'p1': (p1, 'iso'), 'p2': (p2, 'iso'), 'p3': (p3, 'iso'), 'p4': (p4, 'iso'), 'p5': (p5, 'iso'), 'p6': (p6, 'iso'),
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cells = []
    for k, (f, mode) in MODELS.items():
        m = f()
        im = m.render(scale=1) if mode == 'iso' else m.render_front(scale=1)
        c = fit(im)
        c.save(os.path.join(OUT, f'{k}.png'))
        print(k, im.size, len(m.v), 'emissive %.0f%%' % (100 * sum(1 for t in m.v.values() if t[1]) / len(m.v)))
        cells.append(c)
    sh = Image.new('RGBA', (360 * 5, 360 * 2), (28, 30, 42, 255))
    for i, c in enumerate(cells):
        sh.paste(c, ((i % 5) * 360, (i // 5) * 360), c)
    sh.save(os.path.join(OUT, 'sheet_aurafoot.png'))
