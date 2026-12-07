"""team weapontitle: weapon skins s2/s5/s6 + title color nameplates t1..t6.
run: cd design/render-source && python3 team_weapontitle.py
"""
import math, os, random
from PIL import Image, ImageDraw
from eng import V
from wings import pip, segpts
from models2 import plate

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cosmetics')


# ---------------------------------------------------------------- helpers
def bow_curve(H=64, depth=17, base=6, recurve=55.0, n=260):
    """D-shaped bow limb centerline. returns list of (u,z,t,nu,nz) with outward normal."""
    pts = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        u = base + depth * (1 - t * t)
        a = abs(t)
        if a > 0.8: u += recurve * (a - 0.8) ** 2
        z = H / 2 + (H / 2 - 1) * t
        pts.append([u, z, t])
    out = []
    for i, (u, z, t) in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(n, i + 1)]
        du, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(du, dz) or 1
        nu, nz = dz / L, -du / L          # rotate tangent -> right-hand normal
        if nu < 0: nu, nz = -nu, -nz       # outward = away from string (+u)
        out.append((u, z, t, nu, nz))
    return out


def limb_fill(g, curve, rad, colf):
    """fill a thick curve. colf(s, t, u, z) -> (col, emissive); s=-1 inner(string side) .. +1 outer(back)."""
    us = [p[0] for p in curve]; zs = [p[1] for p in curve]
    for u in range(int(min(us)) - 6, int(max(us)) + 7):
        for z in range(int(min(zs)) - 6, int(max(zs)) + 7):
            best = None; bd = 1e9
            for p in curve:
                d = (u + .5 - p[0]) ** 2 + (z + .5 - p[1]) ** 2
                if d < bd: bd, best = d, p
            r = rad(best[2])
            if bd <= r * r:
                pu, pz, t, nu, nz = best
                s = ((u + .5 - pu) * nu + (z + .5 - pz) * nz) / max(r, .5)
                res = colf(max(-1, min(1, s)), t, u, z)
                if res: g[(u, z)] = res


def curve_at(curve, t):
    return min(curve, key=lambda p: abs(p[2] - t))


def shard(g, base, direction, length, width, cols, glint=None):
    """triangular crystal spike in the plate grid. cols=(light, mid, dark)."""
    bu, bz = base; du, dz = direction; L = math.hypot(du, dz); du, dz = du / L, dz / L
    pu, pz = -dz, du
    for j in range(length):
        w = width * (1 - j / length)
        for k in range(-int(w), int(w) + 1):
            u = round(bu + du * j + pu * k * 0.9); z = round(bz + dz * j + pz * k * 0.9)
            c = cols[0] if k < 0 else (cols[1] if k == 0 else cols[2])
            if j == length - 1: c = cols[0]
            g[(u, z)] = (c, False)
    if glint:
        g[(round(bu + du * length), round(bz + dz * length))] = (glint, True)


# ---------------------------------------------------------------- s2 ice longbow
def s2():
    g = {}
    cv = bow_curve(H=66, depth=22, base=7, recurve=50)
    rad = lambda t: 1.6 + 2.1 * (1 - abs(t)) ** 0.8

    def ice(s, t, u, z):
        if abs(t) < 0.11: return None
        if s > 0.62: c = '#264c92'          # far (back) facet edge, deep blue
        elif s > 0.15: c = '#4a8ad6'
        elif s > -0.35: c = '#8fd0fa'
        else: c = '#e6faff'                 # front rim highlight
        if -0.35 < s < 0.62:
            if (u + z) % 7 == 0: c = '#d8f6ff'          # internal refraction streak
            elif (u - 2 * z) % 13 == 0: c = '#3f78c4'   # seen-through back facet
        return (c, False)
    limb_fill(g, cv, rad, ice)
    # crystal shards growing out of the back of the limbs
    for t, ln in ((-0.64, 8), (-0.4, 5), (0.4, 5), (0.64, 8), (-0.83, 5), (0.83, 5), (-0.22, 3), (0.22, 3)):
        p = curve_at(cv, t)
        tip_dir = (p[3] + 0.0, p[4] + (0.7 if t > 0 else -0.7))
        shard(g, (p[0] + p[3] * 1, p[1] + p[4] * 1), tip_dir, ln, 2.2, ('#e6faff', '#7cc0f0', '#2c5aa0'))
    # long crystal tips continuing the limb
    for sgn in (-1, 1):
        p = curve_at(cv, sgn * 0.995)
        shard(g, (p[0], p[1]), (1.0, sgn * 1.6), 7, 1.8, ('#ffffff', '#b8ecff', '#4a86d0'), glint='#e8fdff')
    # bowstring (frost-white), drawn from nock to nock
    a = curve_at(cv, -0.96); b = curve_at(cv, 0.96)
    for (u, z) in segpts((round(a[0]) - 1, round(a[1])), (round(b[0]) - 1, round(b[1]))):
        g[(u, z)] = ('#dff4ff', False)
    # grip: dark blue leather with silver bands
    gp = curve_at(cv, 0)
    gu = round(gp[0]); gz = round(gp[1])
    for z in range(gz - 7, gz + 8):
        for u in range(gu - 3, gu + 3):
            c = '#2a3150' if (z + u) % 3 else '#364068'
            if u == gu - 3: c = '#4a5680'
            if u == gu + 2: c = '#1c2038'
            if abs(z - gz) in (6, 7): c = '#c8d4e8' if u < gu + 1 else '#8a96b4'
            g[(u, z)] = (c, False)
    v = V(); plate(v, g, th=2)
    # frost gem on the grip (front, emissive core)
    v.box(gu - 2, -1, gz - 2, gu + 1, -1, gz + 1, '#7fd8ff', True)
    v.put(gu - 1, -2, gz, '#ffffff', True); v.put(gu - 1, -2, gz - 1, '#bff0ff', True)
    v.put(gu, -2, gz, '#bff0ff', True)
    # nocked ice arrow resting on the string (head glows)
    sz = gz + 1
    for u in range(round(a[0]) - 3, gu + 12): v.put(u, -2, sz, '#cfeeff' if u % 4 else '#e8faff')
    for u, dz in ((round(a[0]) - 3, 1), (round(a[0]) - 3, -1), (round(a[0]) - 2, 1), (round(a[0]) - 2, -1), (round(a[0]) - 1, 1), (round(a[0]) - 1, -1)):
        v.put(u, -2, sz + dz, '#9fdcff')
    hu = gu + 12
    for k, h in enumerate((2, 2, 1, 1, 0)):
        for dz in range(-h, h + 1): v.put(hu + k, -2, sz + dz, '#9ff0ff' if k < 3 else '#e8fdff', True)
    # floating frost motes
    for (u, z) in [(34, 50), (30, 14), (38, 30)]: v.put(u, -1, z, '#cff4ff', True)
    return v


# ---------------------------------------------------------------- s5 wildflower vine bow
def s5():
    g = {}
    cv = bow_curve(H=64, depth=20, base=7, recurve=70)
    rad = lambda t: 1.8 + 2.0 * (1 - abs(t)) ** 0.8
    rnd = random.Random(11)

    def wood(s, t, u, z):
        if s > 0.55: c = '#5e3a24'
        elif s > -0.1: c = '#8c5a34'
        else: c = '#b07a48'
        if -0.1 < s < 0.55 and (z * 3 + u) % 9 == 0: c = '#734a2c'   # grain
        # spiral moss wrap
        if ((t * 38 + s * 1.6) % 5.2) < 1.5 and 0.12 < abs(t) < 0.9:
            c = '#7da84a' if s < 0 else ('#5c8a36' if s < 0.6 else '#456e2c')
        return (c, False)
    limb_fill(g, cv, rad, wood)
    # tendril curls at both tips
    for sgn in (-1, 1):
        p = curve_at(cv, sgn * 0.995)
        cx, cz = p[0] + 4.5, p[1] - sgn * 0.5
        for i in range(48):
            a = i / 47 * 1.7 * math.pi
            r = 4.3 * (1 - i / 60)
            u = round(cx + r * math.cos(a + math.pi)); z = round(cz + sgn * r * math.sin(a + math.pi) * -1)
            g[(u, z)] = ('#6f9a3a' if i % 5 else '#8fbf4a', False)
    # leaves along the back of the limbs
    def leaf(p, ln, ang_bias):
        bu, bz = p[0] + p[3] * 2.2, p[1] + p[4] * 2.2
        du, dz = p[3], p[4] + ang_bias; L = math.hypot(du, dz); du, dz = du / L, dz / L
        pu, pz = -dz, du
        for j in range(ln):
            w = math.sin(math.pi * (j + .5) / ln) * 1.7
            for k in range(-int(round(w)), int(round(w)) + 1):
                u = round(bu + du * j + pu * k); z = round(bz + dz * j + pz * k)
                c = '#9ccf5a' if k < 0 else ('#6fa83e' if k == 0 else '#4f8530')
                g[(u, z)] = (c, False)
    for t, ln, b in ((-0.74, 6, -0.8), (-0.45, 5, -0.5), (0.3, 5, 0.5), (0.58, 6, 0.8), (0.86, 4, 0.9)):
        leaf(curve_at(cv, t), ln, b)
    # string
    a = curve_at(cv, -0.96); b = curve_at(cv, 0.96)
    for (u, z) in segpts((round(a[0]) - 1, round(a[1])), (round(b[0]) - 1, round(b[1]))):
        g[(u, z)] = ('#efe3c8', False)
    # grip: woven leather + twine
    gp = curve_at(cv, 0); gu = round(gp[0]); gz = round(gp[1])
    for z in range(gz - 6, gz + 7):
        for u in range(gu - 3, gu + 3):
            c = '#7a4a2e' if (z // 2 + u) % 2 else '#946038'
            if u == gu + 2: c = '#5a3420'
            if abs(z - gz) == 6: c = '#c9b07a'
            g[(u, z)] = (c, False)
    v = V(); plate(v, g, th=2)
    # moss clumps protruding to the front
    for t in (-0.55, -0.3, 0.2, 0.45, 0.7):
        p = curve_at(cv, t)
        for (du, dz) in ((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1)):
            v.put(round(p[0]) + du, -1, round(p[1]) + dz, '#8fbf4a' if (du + dz) % 2 else '#6f9a3a')
    # flower buds (front, y=-2): petal colour, calyx below
    buds = [(-0.82, '#f4b6c8'), (-0.6, '#fff0c8'), (-0.38, '#cdb4ea'), (0.26, '#f4b6c8'),
            (0.5, '#fff0c8'), (0.76, '#cdb4ea')]
    for t, col in buds:
        p = curve_at(cv, t); u = round(p[0] + p[3] * 1.5); z = round(p[1] + p[4] * 1.5)
        if abs(t) in (0.6, 0.26, 0.76):      # open blossom: plus of petals, honey centre
            for (du, dz) in ((0, 1), (1, 0), (0, -1), (-1, 0)): v.box(u + du, -2, z + dz, u + du, -1, z + dz, col)
            v.put(u, -3, z, '#ffcf5a')
        else:                                 # closed bud with calyx
            v.box(u, -2, z, u + 1, -1, z + 1, col)
            v.put(u, -3, z + 1, '#ffffff')
            v.put(u, -2, z - 1, '#5c8a36'); v.put(u + 1, -2, z - 1, '#5c8a36')
    # open wildflower on the grip (5 petals, honey centre)
    for (du, dz) in ((0, 2), (2, 1), (1, -2), (-1, -2), (-2, 1)):
        v.box(gu - 1 + du, -2, gz + dz, gu + du, -2, gz + dz, '#f7a8c0')
    v.box(gu - 1, -3, gz, gu, -3, gz, '#ffd24a', True)
    # drifting petals
    for (u, z, c) in [(33, 52, '#f7c0d0'), (36, 40, '#fff0c8'), (31, 12, '#cdb4ea')]:
        v.put(u, -1, z, c); v.put(u + 1, -1, z, c)
    return v


# ---------------------------------------------------------------- s6 golden carrot trident
GOLD = ('#fff0a8', '#ffd860', '#f2b83a', '#d48f24', '#a8661a')


def carrot(g, cu, z0, z1, w0, lean=0.0, glints=()):
    """golden carrot pointing up; thick at z0, tip at z1."""
    H = z1 - z0
    for z in range(z0, z1 + 1):
        f = (z - z0) / H
        w = w0 * (1 - f) ** 0.75 + 0.5
        c0 = cu + lean * (z - z0)
        for u in range(int(c0 - w) - 1, int(c0 + w) + 2):
            x = (u + .5 - c0) / max(w, .6)
            if abs(x) > 1: continue
            k = 0 if x < -0.6 else 1 if x < -0.15 else 2 if x < 0.35 else 3 if x < 0.75 else 4
            if (z - z0) % 5 == 2 and -0.4 < x < 0.6 and f < 0.85:   # carrot rings
                k = min(4, k + 1)
            g[(u, z)] = (GOLD[k], False)
    for (gu, gz) in glints:
        for (du, dz) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            g[(gu + du, gz + dz)] = ('#fffbe6', (du, dz) == (0, 0))


def s6():
    g = {}
    cu = 16
    # shaft: honey wood with golden spiral band
    for z in range(0, 29):
        for u in range(cu - 1, cu + 2):
            c = ('#c48a4a', '#a8703a', '#7e5028')[u - cu + 1]
            if (z + (u - cu)) % 6 in (0, 1): c = ('#ffd860', '#f2b83a', '#c08020')[u - cu + 1]
            g[(u, z)] = (c, False)
    # pommel: little golden carrot end
    for z in range(-5, 0):
        w = 1 if z > -3 else 0
        for u in range(cu - w, cu + w + 1): g[(u, z)] = (GOLD[1 if u <= cu else 3], False)
    g[(cu, -6)] = (GOLD[0], False)
    # crossbar: U shape whose ends rise into the side prongs
    for u in range(cu - 12, cu + 13):
        x = (u - cu) / 12
        zb = 28 + round(x * x * 7)
        for k, z in enumerate((zb, zb + 1, zb + 2)):
            g[(u, z)] = (GOLD[(1, 2, 4)[k]] if abs(x) < 0.9 else GOLD[(2, 3, 4)[k]], False)
    for u in range(cu - 2, cu + 3):
        for z in range(25, 32): g[(u, z)] = (GOLD[1] if u < cu else (GOLD[2] if u == cu else GOLD[3]), False)
    # prongs: three golden carrots
    carrot(g, cu, 32, 66, 4.4, glints=((cu - 2, 47),))
    carrot(g, cu - 11, 35, 57, 3.0, lean=-0.05, glints=((cu - 12, 44),))
    carrot(g, cu + 11, 35, 57, 3.0, lean=0.05)
    # carrot ring notches poking out of the silhouette
    for (x, z0, z1, w0) in ((cu, 32, 66, 4.4), (cu - 11, 35, 57, 3.0), (cu + 11, 35, 57, 3.0)):
        for z in range(z0 + 4, z1 - 6, 6):
            f = (z - z0) / (z1 - z0); w = w0 * (1 - f) ** 0.75 + 0.5
            g[(round(x + w) + 1, z)] = (GOLD[4], False)
    v = V(); plate(v, g, th=2)

    # fresh carrot-top leaves (front layer, y=-1..-2) fanning out of each carrot base
    def frond(bu, bz, ang, ln):
        a = math.radians(ang)
        for j in range(ln):
            u = bu + math.cos(a) * j; z = bz + math.sin(a) * j
            a += 0.035 * (1 if math.cos(a) < 0 else -1)
            v.put(u, -2, z, '#4e8f34')
            if 1 <= j < ln - 1:
                w = 1 if j % 3 else 2
                for s in (-1, 1):
                    for k in range(1, w + 1):
                        pu = u - math.sin(a) * s * k; pz = z + math.cos(a) * s * k
                        v.put(pu, -1, pz, '#9ad65e' if s > 0 else '#6aae44')
        v.put(bu + math.cos(a) * ln, -2, bz + math.sin(a) * ln, '#b8ea80')
    for (bu, bz, ang, ln) in ((cu - 2, 33, 128, 9), (cu + 2, 33, 52, 9), (cu - 3, 31, 165, 11), (cu + 3, 31, 15, 11),
                              (cu - 2, 30, 205, 8), (cu + 2, 30, -25, 8)):
        frond(bu, bz, ang, ln)
    for x, sg in ((cu - 11, -1), (cu + 11, 1)):
        frond(x, 36, 90 + sg * 55, 6)
    # gold collar rings at carrot bases (front)
    for x, z in ((cu - 11, 35), (cu, 32), (cu + 11, 35)):
        w = 3 if x == cu else 2
        v.box(x - w, -3, z, x + w, -3, z + 1, GOLD[2]); v.box(x - w, -3, z + 1, x, -3, z + 1, GOLD[0])
    # sparkle particles
    for (u, z) in [(2, 64), (30, 66), (29, 18)]: v.put(u, -1, z, '#fff3b0', True)
    return v


# ---------------------------------------------------------------- titles (pixel nameplates)
G_JEON = [
    "########....##..",
    "########....##..",
    "...##.......##..",
    "..####...#####..",
    ".##..##..#####..",
    "##....##....##..",
    "#......#....##..",
    "............##..",
    "............##..",
    "................",
    ".##.............",
    ".##.............",
    ".##.............",
    ".##.............",
    ".############...",
    ".############...",
]
G_SEOL = [
    "...##.......##..",
    "...##.......##..",
    "..####......##..",
    ".##..##..#####..",
    "##....##.#####..",
    "#......#....##..",
    "............##..",
    "................",
    ".###########....",
    ".###########....",
    "..........##....",
    ".###########....",
    ".###########....",
    ".##.............",
    ".###########....",
    ".###########....",
]
LW, LH, SC = 90, 40, 4


def hexc(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def text_mask(x0, y0, glyphs=(G_JEON, G_SEOL), gap=3):
    m = set(); x = x0
    for gl in glyphs:
        for r, row in enumerate(gl):
            for c, ch in enumerate(row):
                if ch == '#': m.add((x + c, y0 + r))
        x += 14 + gap
    return m


def draw_text(px, x0, y0, top, bot, outline, shadow, hi=None):
    m = text_mask(x0, y0)
    ys = [p[1] for p in m]; ya, yb = min(ys), max(ys)
    # drop shadow + outline
    for (x, y) in m:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1, 2):
                q = (x + dx, y + dy)
                if q in m: continue
                px[q] = shadow if dy == 2 else outline
    for (x, y) in m:
        t = (y - ya) / max(1, yb - ya)
        t = round(t * 4) / 4                       # 5-step pixel banding
        c = mix(hexc(top), hexc(bot), t)
        if hi and (x, y - 1) not in m: c = mix(c, hexc(hi), 0.55)     # top-edge glint
        px[(x, y)] = c


def rect(px, x0, y0, x1, y1, c):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1): px[(x, y)] = hexc(c) if isinstance(c, str) else c


def frame(px, x0, y0, x1, y1, fill, light, dark, cut=2):
    """bevelled plate with chamfered corners."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            dxc = min(x - x0, x1 - x); dyc = min(y - y0, y1 - y)
            if dxc + dyc < cut: continue
            if dxc + dyc == cut or dxc == 0 or dyc == 0:
                c = mix(hexc(light), hexc(dark), round((y - y0) / (y1 - y0) * 3) / 3)
            elif dxc == 1 or dyc == 1:
                c = mix(hexc(fill), (0, 0, 0), 0.35)
            else:
                c = hexc(fill)
            px[(x, y)] = hexc(c) if isinstance(c, str) else c


def diamond(px, cx, cy, r, cols):
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            d = abs(dx) + abs(dy)
            if d > r: continue
            if d == r: c = cols[2]
            elif dx + dy < 0: c = cols[0]
            else: c = cols[1]
            px[(cx + dx, cy + dy)] = hexc(c)
    px[(cx - 1, cy - 1)] = hexc('#ffffff') if r > 2 else px[(cx - 1, cy - 1)]


def finish(px):
    img = Image.new('RGBA', (LW, LH), (0, 0, 0, 0))
    for (x, y), c in px.items():
        if 0 <= x < LW and 0 <= y < LH: img.putpixel((x, y), tuple(c) + (255,))
    return img.resize((LW * SC, LH * SC), Image.NEAREST)


TX, TY = 28, 12   # text origin


def t1():   # ancient gold
    px = {}
    frame(px, 6, 7, 83, 32, '#2a2333', '#d6a640', '#8a5a24')
    for x in range(10, 80, 4): px[(x, 9)] = hexc('#4a3a50')
    for x in range(10, 80, 4): px[(x, 30)] = hexc('#4a3a50')
    # diamond brackets: bar + diamond on each side
    for sx, d in ((14, 1), (75, -1)):
        for y in range(12, 28): px[(sx, y)] = hexc('#d6a640'); px[(sx + d, y)] = hexc('#8a5a24')
        for y in (12, 27):
            for k in range(3): px[(sx + d * k, y)] = hexc('#f5c542')
        diamond(px, sx - 6 * d, 20, 4, ('#ffe48a', '#b87333', '#5a3418'))
    diamond(px, 45, 7, 3, ('#ffe48a', '#b87333', '#5a3418'))
    diamond(px, 45, 32, 2, ('#ffe48a', '#b87333', '#5a3418'))
    draw_text(px, TX, TY, '#F5C542', '#B87333', (26, 16, 20), (14, 8, 12), hi='#fff4c0')
    return finish(px)


def t2():   # nether ember
    px = {}
    frame(px, 6, 9, 83, 32, '#2a1216', '#c2412a', '#5a1416')
    # flame tongues licking up from the top edge
    rnd = random.Random(3)
    x = 8
    while x < 82:
        w = rnd.choice((5, 6, 7)); hmax = rnd.choice((6, 8, 7, 5))
        for i in range(w):
            if x + i >= 82: break
            f = 1 - abs((i - (w - 1) / 2) / ((w + 1) / 2))
            h = max(1, round(hmax * f ** 0.8))
            lean = 1 if (x // 7) % 2 else -1
            for k in range(h):
                xx = x + i + (lean if k > h * 0.6 and h > 3 else 0)
                c = '#c2412a' if k < h * 0.4 else ('#ff5e3a' if k < h * 0.8 else '#ffb347')
                if f > 0.6 and 1 <= k < h - 1: c = '#ffd27a' if k < h * 0.6 else '#ffb347'
                px[(xx, 8 - k)] = hexc(c)
        x += w - 1
    # cracked netherrack bottom with ember glints
    for x in range(10, 80, 7): px[(x, 30)] = hexc('#ff7a3a'); px[(x + 1, 31)] = hexc('#8b1e1e')
    for (x, y) in [(4, 3), (86, 6), (12, 1), (78, 0), (2, 15)]: px[(x, y)] = hexc('#ffb347')
    for sx, d in ((13, 1), (76, -1)):
        for y in range(15, 26): px[(sx, y)] = hexc('#8b1e1e')
        for k in range(3): px[(sx + d * k, 15)] = hexc('#ff5e3a'); px[(sx + d * k, 25)] = hexc('#ff5e3a')
        px[(sx - 4 * d, 20)] = hexc('#ff7a3a'); px[(sx - 4 * d, 19)] = hexc('#ffb347'); px[(sx - 4 * d, 21)] = hexc('#c2412a')
    draw_text(px, TX, TY + 2, '#FF5E3A', '#8B1E1E', (24, 6, 8), (10, 2, 4), hi='#ffc070')
    return finish(px)


def t3():   # glacier crystal
    px = {}
    frame(px, 6, 7, 83, 30, '#10223a', '#d8f6ff', '#3a86ff')
    # icicles hanging from the bottom edge
    for x in range(9, 81):
        h = [0, 3, 1, 5, 2, 0, 4, 1][x % 8]
        for k in range(h): px[(x, 31 + k)] = hexc('#b8f2ff' if k < h - 1 else '#ffffff') if k else hexc('#7ec8f0')
    # frost line on top
    for x in range(9, 81, 3): px[(x, 6)] = hexc('#e8fbff')
    # snowflake crystals left/right
    for cx in (15, 74):
        for k in range(-4, 5):
            px[(cx + k, 19)] = hexc('#b8f2ff'); px[(cx, 19 + k)] = hexc('#b8f2ff')
            if abs(k) <= 2: px[(cx + k, 19 + k)] = hexc('#7ec8f0'); px[(cx + k, 19 - k)] = hexc('#7ec8f0')
        px[(cx, 19)] = hexc('#ffffff')
        for (dx, dy) in ((-4, 0), (4, 0), (0, -4), (0, 4)): px[(cx + dx, 19 + dy)] = hexc('#ffffff')
    draw_text(px, TX, TY, '#B8F2FF', '#3A86FF', (8, 16, 36), (4, 8, 22), hi='#ffffff')
    return finish(px)


def t4():   # dawn lavender
    px = {}
    frame(px, 6, 8, 83, 31, '#2e2540', '#e0bbe4', '#957dad', cut=4)
    # crescent moon at left, stars around
    cx, cy = 16, 19
    for dx in range(-7, 8):
        for dy in range(-7, 8):
            if dx * dx + dy * dy <= 34 and (dx - 3) ** 2 + (dy + 1) ** 2 > 22:
                edge = (dx - 3) ** 2 + (dy + 1) ** 2 <= 30
                px[(cx + dx, cy + dy)] = hexc('#e0bbe4' if edge else ('#fff6dc' if dy < 0 else '#f3d6e8'))
    def star(x, y, big=False):
        px[(x, y)] = hexc('#ffffff')
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)): px[(x + dx, y + dy)] = hexc('#e0bbe4')
        if big:
            for (dx, dy) in ((2, 0), (-2, 0), (0, 2), (0, -2)): px[(x + dx, y + dy)] = hexc('#957dad')
    star(74, 16, True); star(79, 24); star(70, 26)
    for (x, y) in [(3, 4), (86, 4), (45, 3), (20, 36), (64, 36), (88, 30)]: star(x, y)
    for x in range(10, 80, 2): px[(x, 30)] = hexc('#4a3a60')
    draw_text(px, TX + 1, TY, '#E0BBE4', '#957DAD', (30, 20, 46), (18, 12, 30), hi='#fff4ff')
    return finish(px)


def t5():   # peach cotton cloud
    px = {}
    frame(px, 6, 9, 83, 30, '#35314f', '#ffd1dc', '#bce7fd', cut=4)

    def cloud(cx, cy, s, tint):
        for (ox, oy, r) in ((0, 0, 3 * s), (-3 * s, 1, 2 * s), (3 * s, 1, 2 * s + 0.3), (-1.5 * s, -2 * s, 2 * s)):
            for dx in range(-6 * s, 6 * s + 1):
                for dy in range(-6 * s, 6 * s + 1):
                    if dx * dx + dy * dy <= r * r + 0.5:
                        x, y = int(cx + ox + dx), int(cy + oy + dy)
                        c = '#ffffff' if dy < -r / 3 else ('#fff5f8' if dy < r / 3 else tint)
                        px[(x, y)] = hexc(c)
    cloud(10, 10, 1, '#ffd1dc'); cloud(80, 29, 1, '#bce7fd'); cloud(84, 11, 1, '#ffd1dc'); cloud(6, 29, 1, '#bce7fd')
    # tiny hearts / sparkles
    for (x, y, c) in [(46, 4, '#ffd1dc'), (40, 35, '#bce7fd'), (52, 35, '#ffd1dc')]:
        for (dx, dy) in ((0, 0), (-1, -1), (1, -1), (-1, 0), (1, 0), (0, 1)): px[(x + dx, y + dy)] = hexc(c)
    draw_text(px, TX, TY, '#FFD1DC', '#BCE7FD', (40, 30, 66), (24, 18, 44), hi='#ffffff')
    return finish(px)


def t6():   # moss forest sprout
    px = {}
    frame(px, 6, 10, 83, 31, '#1f2a1c', '#a8e6cf', '#3e7e2a', cut=3)
    # moss drips along the top edge
    for x in range(8, 82):
        h = [1, 2, 1, 0, 2, 3, 1, 0, 1, 2][x % 10]
        for k in range(h): px[(x, 11 + k)] = hexc('#56ab2f' if k == 0 else '#3e7e2a')
    # three-leaf sprout growing out of the top centre
    for y in range(5, 11): px[(45, y)] = hexc('#56ab2f'); px[(46, y)] = hexc('#3e7e2a')
    L = ['##.....',
         '####...',
         '.#####.',
         '..#####',
         '....###']
    for r, row in enumerate(L):
        for c, ch in enumerate(row):
            if ch == '#':
                col = '#a8e6cf' if c < 3 else ('#7cc86a' if c < 5 else '#56ab2f')
                px[(44 - 7 + c, 1 + r)] = hexc(col)          # left leaf
                px[(47 + 6 - c, 1 + r)] = hexc(col)          # right leaf (mirrored)
    # leaf sprigs left/right inside the plate
    def sprig(x0, d):
        for k in range(9): px[(x0 + d * (k // 3), 25 - k)] = hexc('#3e7e2a')
        for (dx, dy, c) in ((1, 0, '#7cc86a'), (2, -1, '#a8e6cf'), (1, -1, '#56ab2f'), (2, 0, '#56ab2f'), (3, -1, '#7cc86a')):
            for base in (22, 18):
                px[(x0 + d * (dx + (25 - base) // 3), base + dy)] = hexc(c)
                px[(x0 + d * ((25 - base) // 3 - dx + 1), base + dy - 1)] = hexc(c)
        px[(x0 + d * 2, 15)] = hexc('#a8e6cf'); px[(x0 + d * 2, 14)] = hexc('#d8f5c0')
    sprig(14, 1); sprig(75, -1)
    for (x, y) in [(10, 7), (80, 6), (85, 34), (4, 34), (30, 6), (62, 5)]: px[(x, y)] = hexc('#d8f5c0')
    draw_text(px, TX, TY + 2, '#A8E6CF', '#56AB2F', (14, 28, 14), (8, 16, 8), hi='#f0fff4')
    return finish(px)


# ---------------------------------------------------------------- run
MODELS = {'s2': (s2, 'front'), 's5': (s5, 'front'), 's6': (s6, 'front')}
TITLES = {'t1': t1, 't2': t2, 't3': t3, 't4': t4, 't5': t5, 't6': t6}


def cell(im, Wc=360, Hc=360):
    s = min((Wc - 20) / im.width, (Hc - 20) / im.height, 1.0)
    im2 = im.resize((int(im.width * s), int(im.height * s)), Image.NEAREST) if s < 1 else im
    c = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); c.paste(im2, ((Wc - im2.width) // 2, (Hc - im2.height) // 2), im2)
    return c


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cells = []
    for k, (f, mode) in MODELS.items():
        v = f(); im = v.render_front(scale=2) if mode == 'front' else v.render(scale=2)
        c = cell(im); c.save(os.path.join(OUT, f'{k}.png')); cells.append(c)
    tcells = []
    for k, f in TITLES.items():
        im = f(); assert im.size == (360, 160); im.save(os.path.join(OUT, f'{k}.png')); tcells.append(im)
    sh = Image.new('RGBA', (1080 + 40, 360 + 2 * 170 + 30), (28, 30, 42, 255))
    for i, c in enumerate(cells): sh.paste(c, (10 + i * 370, 10), c)
    for i, c in enumerate(tcells): sh.paste(c, (10 + (i % 3) * 370, 380 + (i // 3) * 170), c)
    sh.save(os.path.join(OUT, 'sheet_weapontitle.png'))
    print('ok')
