# team_boss: 12 boss voxel creatures (iso 3/4 view). Creatures face +y (lower-left in iso).
import math, random, os, sys
from eng import V
from PIL import Image

R = random.Random(7)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bosses')

# ---------------- helpers ----------------
def pick(pal, w=None):
    if isinstance(pal, str): return pal
    if w is None:
        n = len(pal); w = [1 + min(i, n - 1 - i) * 2 for i in range(n)]
    return R.choices(pal, w)[0]

def T(v, x0, y0, z0, x1, y1, z1, pal, e=False, w=None):
    """textured box: each voxel picks a shade from pal"""
    if x0 > x1: x0, x1 = x1, x0
    if y0 > y1: y0, y1 = y1, y0
    if z0 > z1: z0, z1 = z1, z0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): v.put(x, y, z, pick(pal, w), e)

def MX(v, x0, y0, z0, x1, y1, z1, pal, e=False, cx=0):
    """mirrored textured box about x=cx (x0..x1 given for +x side)"""
    T(v, cx + x0, y0, z0, cx + x1, y1, z1, pal, e)
    T(v, cx - x1, y0, z0, cx - x0, y1, z1, pal, e)

def rod(v, p, q, r, pal, e=False):
    """thick limb from p to q, square cross-section half-size r (float ok)"""
    n = int(max(abs(q[i] - p[i]) for i in range(3)) * 2) + 1
    for i in range(n + 1):
        f = i / n; c = [p[j] + (q[j] - p[j]) * f for j in range(3)]
        rr = r(f) if callable(r) else r
        ri = int(math.floor(rr))
        for dx in range(-ri, ri + 1 if rr - ri < 0.5 else ri + 2):
            for dy in range(-ri, ri + 1 if rr - ri < 0.5 else ri + 2):
                for dz in range(-ri, ri + 1 if rr - ri < 0.5 else ri + 2):
                    v.put(c[0] + dx, c[1] + dy, c[2] + dz, pick(pal), e)

def blob(v, cx, cy, cz, rx, ry, rz, pal, e=False, rough=0.0):
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                if d <= 1 + (R.random() - 0.5) * rough: v.put(x, y, z, pick(pal), e)

def rm(v, x, y, z): v.v.pop((int(round(x)), int(round(y)), int(round(z))), None)

def has(v, x, y, z): return (x, y, z) in v.v

def topcoat(v, pal, prob=1.0, depth=1, where=lambda x, y, z: True):
    """recolor voxels whose top face is exposed (moss, snow, ...)"""
    tops = [(x, y, z) for (x, y, z) in v.v if (x, y, z + 1) not in v.v and not v.v[(x, y, z)][1] and where(x, y, z)]
    for (x, y, z) in tops:
        if R.random() < prob:
            d = depth if isinstance(depth, int) else R.choice(depth)
            for k in range(d):
                if (x, y, z - k) in v.v and not v.v[(x, y, z - k)][1]: v.put(x, y, z - k, pick(pal))

def emi_ratio(v):
    vis = [k for k in v.v if (k[0], k[1], k[2] + 1) not in v.v or (k[0] + 1, k[1], k[2]) not in v.v or (k[0], k[1] + 1, k[2]) not in v.v]
    em = sum(1 for k in vis if v.v[k][1])
    return em / max(1, len(vis))

# ---------------- palettes ----------------
STONE = ['#45484e', '#555960', '#666a70', '#777b80']
MOSS = ['#3b5e26', '#4b742c', '#5b8633', '#6e963c']
BASALT = ['#1c1a21', '#26242c', '#323038', '#403d46']
LAVA = ['#ff6a1a', '#ff8a2a']
OBS = ['#120c1a', '#1a1324', '#231a30', '#2d2240']
ENDP = ['#4a3270', '#5a3d82']

# =============== b01 moss colossus ===============
def b01():
    v = V(); S = STONE
    # stubby legs, gap between
    T(v, -11, -4, 0, -4, 4, 12, S); T(v, 4, -4, 0, 11, 4, 12, S)
    T(v, -12, -4, 0, -4, 7, 3, S); T(v, 4, -4, 0, 12, 7, 3, S)
    T(v, -11, -6, 12, 11, 5, 16, S)                 # pelvis
    T(v, -12, -7, 16, 12, 6, 25, S)                 # belly
    T(v, -14, -8, 25, 14, 9, 33, S)                 # chest (forward)
    T(v, -13, -8, 34, 13, 7, 36, S)
    T(v, -10, -10, 37, 10, 3, 41, S)                # hunched back ridge
    T(v, -6, -9, 42, 6, -1, 44, S)
    # head jutting forward, below the back ridge
    HD = ['#34373c', '#3e4146', '#4a4d52']
    T(v, -6, 8, 31, 6, 10, 32, '#1e2024')           # dark neck gap
    T(v, -5, 8, 33, 5, 16, 42, HD)
    T(v, -6, 15, 40, 6, 18, 42, '#2a2c30')          # brow
    T(v, -4, 17, 33, 4, 17, 35, HD)                 # jaw
    T(v, -4, 17, 36, 4, 17, 39, '#1a1c20')          # eye shadow band
    for x in (-3, -2, 2, 3):
        for z in (37, 38): v.put(x, 18, z, '#c8ff7a', True)
    # BIG right arm (asymmetric): boulder shoulder, separated from torso
    blob(v, 22, 0, 38, 8.5, 8.5, 7.5, S, rough=0.3)
    T(v, 19, -4, 20, 27, 5, 32, S)                  # upper arm
    T(v, 18, -2, 8, 30, 10, 20, S)                  # forearm
    T(v, 17, 2, 0, 31, 17, 8, S)                    # fist slammed on ground
    for k in range(4): T(v, 17 + k * 4, 17, 1, 19 + k * 4, 18, 6, S)
    # small left arm, hanging, separated
    blob(v, -18, 0, 35, 5, 5.5, 5, S, rough=0.2)
    T(v, -21, -3, 22, -17, 3, 32, S)
    T(v, -22, -1, 11, -16, 6, 22, S)
    T(v, -23, 0, 6, -16, 8, 11, S)
    for k in range(3): T(v, -22 + k * 3, 9, 5, -21 + k * 3, 9, 7, S)
    # moss blankets tops, short drips
    topcoat(v, MOSS, prob=0.92, depth=(1, 1, 2, 3))
    for (x, y, z0, L) in [(-13, 10, 25, 5), (-9, 10, 25, 3), (9, 10, 25, 4), (13, 10, 25, 6),
                          (30, 11, 8, 3), (21, 11, 8, 4), (-22, 7, 11, 3), (26, 6, 20, 5), (-8, 18, 39, 3), (6, 18, 39, 2)]:
        for k in range(L): v.put(x, y, z0 - k, MOSS[k % 2 + 1])
    # mushrooms + ferns on shoulder boulder
    T(v, 24, -1, 45, 24, -1, 48, '#d8cdb0'); T(v, 22, -3, 49, 26, 1, 50, '#8a3a2e'); T(v, 23, -2, 51, 25, 0, 51, '#a44a36')
    v.put(23, -3, 50, '#e8dcc4'); v.put(26, 0, 50, '#e8dcc4')
    T(v, 18, 4, 44, 18, 4, 45, '#d8cdb0'); T(v, 17, 3, 46, 19, 5, 46, '#a44a36')
    for (x, y, h) in [(27, 3, 5), (28, 4, 4), (16, -4, 4), (-20, 1, 4), (-17, -2, 3), (-4, -6, 3), (5, -7, 4)]:
        for k in range(h): v.put(x + (k > 2), y, (45 if x > 10 else 40 if x < -10 else 44) + k, MOSS[3 - (k % 2)])
    # spore core in chest with cracks
    T(v, -5, 10, 24, 5, 10, 31, '#2f3236')
    T(v, -3, 10, 25, 3, 11, 30, '#9ee04a', True)
    T(v, -1, 11, 26, 1, 11, 29, '#e4ff9c', True)
    for (x, z) in [(-6, 31), (-7, 32), (-8, 34), (6, 23), (7, 22), (6, 31), (7, 33), (-6, 23), (-7, 21)]:
        v.put(x, 10, z, '#9ee04a', True)
    # falling moss debris + floating spores
    for (x, y, z) in [(34, 6, 13), (36, 10, 9), (-26, 5, 17), (-27, 10, 13), (-12, 14, 8), (12, 20, 12)]:
        T(v, x, y, z, x + 1, y + 1, z + 1, MOSS)
    for (x, y, z) in [(-4, 14, 22), (4, 15, 20), (-8, 13, 17), (9, 14, 27), (0, 18, 16)]:
        v.put(x, y, z, '#c8ff7a', True)
    return v

# =============== b02 frost sorcerer ===============
def b02():
    v = V()
    CL = ['#1f3462', '#28427a', '#30508c', '#3a5e9a']
    ICE = ['#8cc4e4', '#a9d8ef', '#cfeefc']
    # floating robe: wide at hem, narrow up top
    for z in range(8, 31):
        f = (z - 8) / 22
        wx = round(12 - 6 * f); wy = round(8 - 3 * f)
        for x in range(-wx, wx + 1):
            for y in range(-wy, wy + 1):
                c = pick(CL)
                if abs(x) == wx and z % 3 == 0: c = '#5a80b8'
                v.put(x, y, z, c)
    # frost embroidery strips down robe front and hem band
    for z in range(8, 30):
        f = (z - 8) / 22; wy = round(8 - 3 * f)
        for x in (-2, 2): v.put(x, wy, z, ICE[(z // 2) % 3])
        if z < 11:
            for x in range(-12, 13): v.put(x, round(8 - 3 * f), z, ICE[(x + z) % 3])
    # jagged ice hem shards hanging down
    for x in range(-12, 13, 2):
        L = 3 + (abs(x * 7 + 3) % 5)
        for k in range(L):
            for y in (7, 8):
                if k < L - 1 or y == 8: v.put(x, y, 7 - k, ICE[k % 3])
    for y in range(-7, 7, 3):
        L = 2 + (abs(y * 5) % 4)
        for k in range(L): v.put(12, y, 7 - k, ICE[k % 3])
    # crystal mantle collar with up/outward spikes
    for x in range(-11, 12):
        for y in range(-6, 7):
            v.put(x, y, 29, pick(ICE)); v.put(x, y, 30, pick(ICE))
    for (x, y, h, lean) in [(-10, 0, 7, -1), (-8, 5, 5, -1), (-6, -4, 6, 0), (10, 0, 8, 1), (8, 5, 6, 1), (6, -4, 5, 0),
                            (-11, -5, 4, -1), (11, -5, 5, 1)]:
        for k in range(h):
            xx = x + lean * (k // 2)
            v.put(xx, y, 31 + k, ICE[2 if k > h - 3 else 1])
            if k < h - 2: v.put(xx, y + 1, 31 + k, ICE[0])
    # hood + face
    T(v, -5, -4, 31, 5, 5, 42, CL)
    T(v, -4, -3, 43, 4, 4, 43, CL)
    T(v, -3, 5, 32, 3, 5, 40, '#121828')
    T(v, -2, 4, 33, 2, 4, 39, '#0c1020')
    for x in (-2, 2): v.put(x, 5, 37, '#c8f6ff', True)
    v.put(-2, 5, 36, '#8fe6ff', True); v.put(2, 5, 36, '#8fe6ff', True)
    # beard of icicles
    for x in range(-2, 3):
        for k in range(3 + (x % 2) * 2): v.put(x, 6, 33 - k, ICE[(k + x) % 3])
    # broken ice crown
    for x in range(-5, 6):
        for y in (-4, 5):
            v.put(x, y, 44, ICE[2])
    for y in range(-4, 6):
        for x in (-5, 5): v.put(x, y, 44, ICE[2])
    for (x, y, h) in [(-5, 5, 4), (-2, 5, 6), (1, 5, 2), (4, 5, 5), (5, 0, 4), (-5, 0, 3), (5, -4, 2), (-1, -4, 4)]:
        for k in range(h): v.put(x, y, 45 + k, ICE[1 if k < h - 1 else 2])
    v.put(1, 6, 46, ICE[2]); v.put(2, 6, 47, ICE[1])  # broken shard
    # right sleeve -> forward hand on staff
    T(v, 9, -2, 21, 13, 4, 29, CL)
    T(v, 10, 4, 20, 13, 9, 24, CL)
    T(v, 10, 9, 19, 13, 10, 25, ICE[0])
    T(v, 11, 10, 20, 12, 11, 23, '#b8c8dc')
    # staff
    for z in range(1, 50): v.put(11, 11, z, '#3a4664' if z % 5 else '#8cc4e4'); v.put(12, 11, z, '#4a5878')
    for (dx, dy, h) in [(0, 0, 9), (-2, 0, 5), (2, 0, 6), (0, -1, 4), (1, 1, 7)]:
        for k in range(h):
            v.put(11 + dx + (k > h * 0.7) * (1 if dx > 0 else -1 if dx < 0 else 0), 11 + dy, 50 + k, '#e6fbff' if k > h - 3 else '#9fe8ff', True)
    # left arm raised, casting
    T(v, -13, -2, 23, -9, 4, 30, CL)
    T(v, -17, 0, 27, -13, 4, 31, CL)
    T(v, -19, 1, 28, -17, 3, 30, '#b8c8dc')
    # floating ice shards orbiting left hand and base
    for (x, y, z, h) in [(-22, 2, 34, 4), (-24, -2, 28, 3), (-21, 6, 24, 3), (-14, 12, 4, 3), (16, 4, 2, 3), (-6, -12, 3, 3)]:
        for k in range(h): v.put(x, y, z + k, ICE[1 + (k == h // 2)])
        v.put(x - 1, y, z + h // 2, ICE[0]); v.put(x + 1, y, z + h // 2, ICE[0])
    return v

# =============== b03 lava scorpion ===============
def b03():
    v = V(); B = BASALT
    # cephalothorax + head
    T(v, -9, 10, 5, 9, 24, 13, B)
    T(v, -7, 24, 6, 7, 28, 11, B)
    T(v, -8, 12, 14, 8, 22, 14, B[2:])
    for y in range(12, 23, 3): T(v, -8, y, 14, 8, y, 14, '#4a4652')
    for (x, y) in [(-2, 24), (2, 24), (-1, 25), (1, 25), (-4, 23), (4, 23)]: v.put(x, y, 14, '#ffb347', True)
    # mandibles
    for s in (-1, 1): T(v, s * 2, 29, 5, s * 4, 31, 7, B)
    # abdomen segments with lava gaps
    for i in range(5):
        y1 = 8 - 7 * i; y0 = y1 - 5; w = 10 - i
        T(v, -w, y0, 5, w, y1, 12 - (i > 2), B)
        T(v, -w + 1, y0 + 1, 13 - (i > 2), w - 1, y1 - 1, 13 - (i > 2), B[2:])
        T(v, -w + 1, y1 + 1, 6, w - 1, y1 + 1, 11 - (i > 2), LAVA, True)
        for x in (-w + 2, 0, w - 2): v.put(x, y0 + 2, 13 - (i > 2) + 1, '#4a4652')
    # tail: curled path, segments with lava joints
    path = [(-30, 10), (-36, 18), (-38, 27), (-35, 36), (-28, 43), (-19, 46), (-11, 44), (-6, 39)]
    for i in range(len(path) - 1):
        (ya, za), (yb, zb) = path[i], path[i + 1]
        r = 3.2 - i * 0.25
        rod(v, (0, ya, za), (0, ya + (yb - ya) * 0.78, za + (zb - za) * 0.78), r, B)
        rod(v, (0, ya + (yb - ya) * 0.86, za + (zb - za) * 0.86), (0, yb, zb), max(1, r - 1.3), LAVA, True)
    # stinger bulb + needle
    blob(v, 0, -5, 37, 3.6, 4.2, 3.6, B)
    for (y, z) in [(-4, 39), (-3, 37), (-5, 35)]: v.put(2, y, z, '#ff6a1a', True); v.put(-2, y, z, '#ff6a1a', True)
    for k, (y, z) in enumerate([(-1, 35), (0, 34), (1, 32), (2, 31), (2, 30)]):
        v.put(0, y, z, '#ffd08a' if k > 2 else '#ff8a2a', True); v.put(1, y, z, '#ff6a1a', True)
    # claws
    for s in (-1, 1):
        rod(v, (s * 8, 22, 9), (s * 14, 28, 9), 1.6, B)
        v.put(s * 11, 25, 11, '#ff6a1a', True)
        T(v, s * 12, 28, 4, s * 21, 37, 12, B)
        T(v, s * 13, 29, 13, s * 20, 36, 13, B[2:])
        T(v, s * 13, 38, 9, s * 19, 45, 12, B)        # upper finger
        T(v, s * 14, 46, 9, s * 18, 47, 11, '#4a4652')
        T(v, s * 13, 38, 4, s * 18, 43, 6, B)         # lower finger
        T(v, s * 14, 37, 7, s * 18, 37, 8, LAVA, True)  # glowing inner jaw
        for z in (6, 9, 12): v.put(s * 12, 33, z, '#ff6a1a', True)
    # legs 4/side
    for s in (-1, 1):
        for j, y in enumerate([18, 12, 5, -2]):
            kx = s * (17 + (j == 0)); fy = y + (4 - j * 2)
            rod(v, (s * 9, y, 9), (kx, y + 1, 16), 1.2, B)
            rod(v, (kx, y + 1, 16), (s * 22, fy, 1), 1.0, B)
            v.put(kx, y + 1, 17, '#ff8a2a', True)
            T(v, s * 22, fy, 0, s * 22 + s, fy + 1, 1, '#403d46')
    # embers
    for (x, y, z) in [(5, -12, 18), (-6, -20, 22), (3, 2, 20), (12, 15, 18)]: v.put(x, y, z, '#ffa040', True)
    return v

# =============== b04 end rift guardian knight ===============
def b04():
    v = V(); O = OBS; TR = '#4a3270'
    for s in (-1, 1):
        MX(v, 2, -3, 0, 8, 3, 15, O) if s == 1 else None
    T(v, -8, -3, 0, -1, 6, 3, O); T(v, 1, -3, 0, 8, 6, 3, O)          # sabatons
    for s in (-1, 1):
        T(v, min(s * 2, s * 8), 4, 9, max(s * 2, s * 8), 4, 11, O[3])  # knee plates
        v.put(s * 5, 5, 10, TR)
    T(v, -9, -4, 14, 9, 4, 19, O)                                       # tasset
    for x in range(-8, 9, 3): T(v, x, 5, 12, x + 1, 5, 19, O[2])
    T(v, -10, -5, 19, 10, 5, 32, O)                                     # torso
    T(v, -8, 6, 21, 8, 6, 31, O[3]); T(v, -6, 7, 24, 6, 7, 30, '#352850')
    T(v, -11, -5, 18, 11, 5, 19, TR)                                    # belt trim
    # chest rift cracks
    for (x, z) in [(0, 29), (0, 28), (1, 27), (1, 26), (0, 25), (-1, 24), (2, 25), (3, 24), (-2, 23), (-1, 28), (-2, 29)]:
        v.put(x, 8 if 24 <= z <= 30 and abs(x) <= 6 else 7, z, '#c070ff', True)
    # pauldrons layered
    for s in (-1, 1):
        a, b = (9, 18)
        MX(v, 9, -7, 30, 18, 7, 36, O) if s == 1 else None
        MX(v, 11, -6, 27, 18, 6, 29, O) if s == 1 else None
        MX(v, 13, -5, 24, 18, 5, 26, O) if s == 1 else None
    for z in (30, 27, 24):
        for x in range(9, 19):
            for s in (-1, 1):
                if (s * x, 7 if z == 30 else 6 if z == 27 else 5, z) in v.v: v.put(s * x, 7 if z == 30 else 6 if z == 27 else 5, z, TR)
    for s in (-1, 1):
        for (x, y, h) in [(13, 0, 6), (16, -2, 4), (11, 3, 3)]:
            for k in range(h): v.put(s * x, y, 37 + k, O[3] if k < h - 1 else '#5a3d82')
    # arms + gauntlets
    MX(v, 11, -2, 14, 15, 3, 24, O)
    MX(v, 10, -3, 10, 16, 4, 15, O)
    # sword planted on right side
    T(v, 19, 3, 0, 21, 4, 22, '#1a1324'); T(v, 20, 4, 1, 20, 4, 21, '#b070f0', True)
    T(v, 19, 4, 0, 21, 4, 0, '#2d2240')
    T(v, 15, 2, 23, 25, 5, 24, OBS[3]); v.put(15, 5, 24, '#5a3d82'); v.put(25, 5, 24, '#5a3d82')
    T(v, 19, 3, 25, 21, 4, 29, '#3a2a28'); T(v, 19, 3, 30, 21, 5, 31, '#5a3d82'); v.put(20, 5, 31, '#e0b0ff', True)
    rod(v, (15, 1, 22), (18, 3, 27), 1.5, O)  # right forearm reaching to grip
    T(v, 17, 2, 25, 22, 6, 28, O)
    # helm
    T(v, -4, -4, 32, 4, 5, 41, O)
    T(v, -5, -3, 33, 5, 4, 40, O)
    T(v, -3, 6, 33, 3, 6, 38, O[2])
    T(v, -3, 6, 36, 3, 6, 36, '#c070ff', True)
    v.put(0, 6, 37, '#e8c0ff', True)
    T(v, 0, -4, 42, 0, 4, 43, '#5a3d82')                                 # crest
    for s in (-1, 1):                                                   # horns
        for k, (x, z) in enumerate([(5, 39), (6, 40), (7, 41), (7, 42), (8, 43), (8, 44), (8, 45), (7, 46)]):
            v.put(s * x, 0, z, O[2] if k < 6 else '#5a3d82'); v.put(s * x, 1, z, O[1])
    # orbiting end crystal shards
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.4
        x = 15 * math.cos(a); y = 11 * math.sin(a); z = 44 + 3 * math.sin(a * 2)
        big = i % 2 == 0
        h = 4 if big else 3
        for k in range(h):
            v.put(x, y, z + k, '#e0b0ff' if k == h // 2 else '#9a5ae0', k == h // 2 or big)
        v.put(x + 1, y, z + h // 2, '#7a4fb0'); v.put(x - 1, y, z + h // 2, '#7a4fb0')
    return v

# =============== b05 swamp cauldron witch ===============
def b05():
    v = V()
    CL = ['#2e3324', '#3a4030', '#4a5038', '#58603f']
    SK = ['#6f7d52', '#7f8f5e', '#8d9e68']
    HAT = ['#241f2c', '#2e2838', '#3a3346']
    IRON = ['#1e1d22', '#2a292f', '#36353c', '#44434a']
    MG = ['#5a2e26', '#6b3a2e', '#7f4636']
    # boots
    T(v, -5, -1, 0, -2, 4, 3, '#2a2228'); T(v, 2, -1, 0, 5, 4, 3, '#2a2228')
    # skirt with ragged hem
    for z in range(3, 17):
        w = 9 - (z - 3) // 5
        for x in range(-w, w + 1):
            for y in range(-6, 7):
                if z < 5 and (x * 3 + y) % 4 == 0: continue
                v.put(x, y, z, pick(CL))
    # hunched torso leaning forward
    for z in range(17, 27):
        off = (z - 17) // 2
        T(v, -7, -5 + off, z, 7, 5 + off, z, CL)
    T(v, -8, -2, 25, 8, 9, 27, CL)  # shawl
    for x in range(-8, 9, 2): v.put(x, 10, 25, '#5a6044'); v.put(x, 10, 24, '#4a5038')
    # head forward and low
    T(v, -4, 8, 20, 4, 15, 28, SK)
    T(v, -1, 16, 21, 1, 18, 25, SK); v.put(0, 19, 21, SK[0]); v.put(0, 19, 20, SK[1])  # hooked nose
    v.put(1, 16, 26, '#4a5a34')  # wart
    for x in (-3, 3): v.put(x, 16, 25, '#e8d070'); v.put(x, 16, 26, '#1c1820')
    T(v, -2, 16, 21, 2, 16, 21, '#2a2228')  # mouth
    T(v, -5, 7, 23, 5, 14, 28, '#6a6a5a'); T(v, -4, 8, 22, 4, 15, 28, SK)  # stringy hair under hat
    for x in (-5, 5):
        for k in range(7): v.put(x, 10 + (k % 3), 26 - k, '#8a8a78' if k % 2 else '#6a6a5a')
    # crooked hat
    T(v, -9, 3, 29, 9, 20, 29, HAT)
    T(v, -6, 6, 30, 6, 17, 31, HAT); T(v, -6, 6, 31, 6, 17, 31, '#5a3d4a')
    T(v, -5, 7, 32, 5, 16, 34, HAT)
    T(v, -4, 6, 35, 4, 14, 37, HAT)
    T(v, -3, 4, 38, 3, 11, 40, HAT)
    T(v, -2, 2, 41, 2, 8, 42, HAT)
    T(v, -1, -1, 42, 1, 3, 43, HAT)
    T(v, -1, -4, 41, 0, -1, 41, HAT); v.put(0, -5, 40, HAT[2]); v.put(0, -5, 39, HAT[2])
    T(v, 2, 13, 33, 4, 13, 35, '#5a4a3a')  # patch
    # cauldron on back
    for z in range(16, 33):
        r = 9 if 19 <= z <= 29 else (8 if z in (17, 18, 30) else 6)
        for x in range(-r, r + 1):
            for y in range(-19, -19 + 2 * 6 + 1):
                dy = y + 13
                if abs(x) + abs(dy) * 1.4 > r + 6: continue
                if abs(dy) > 6: continue
                v.put(x, y, z, pick(IRON))
    T(v, -10, -20, 32, 10, -6, 33, IRON[2:])
    T(v, -8, -18, 33, 8, -8, 33, '#7cbf3e', True)
    T(v, -6, -16, 33, 6, -10, 33, '#a8e05a', True)
    for (x, y) in [(-3, -14), (2, -11), (4, -15), (-6, -12)]: v.put(x, y, 34, '#d4ff8a', True)
    for (x, y, z, r) in [(-2, -13, 36, 1.4), (3, -12, 38, 1.0), (0, -15, 41, 1.6), (-4, -11, 44, 0.9), (2, -14, 46, 1.1)]:
        blob(v, x, y, z, r + .3, r + .3, r + .3, ['#a8e05a', '#c8f080'], True)
    for (x, L) in [(-9, 4), (9, 5), (5, 3)]:
        for k in range(L): v.put(x, -6 if x != 5 else -5, 31 - k, '#8ad048', True)
    for x in (-10, 10): T(v, x, -14, 26, x, -12, 28, IRON[3])          # handles
    # straps
    for x in (-5, 5):
        for z in range(18, 28): v.put(x, -6 + (z - 18) // 3, z, '#5a3a26')
    # fire under cauldron? no - stool of pots. dangling bottles
    for (x, c) in [(-7, '#6a4a8a'), (7, '#3a6a6a')]:
        T(v, x, -6, 13, x, -6, 15, c); v.put(x, -6, 16, '#5a3a26')
    # right arm to staff
    rod(v, (8, 6, 24), (12, 14, 20), 1.3, CL)
    T(v, 11, 13, 19, 13, 16, 22, SK)
    # mangrove staff, bent with root crown
    pts = [(13, 16, 0), (12, 15, 8), (13, 15, 16), (12, 16, 24), (13, 17, 32), (12, 16, 38)]
    for a, b in zip(pts, pts[1:]): rod(v, a, b, 0.6, MG)
    for (dx, dy, dz) in [(-4, 0, 3), (4, 1, 4), (0, -4, 5), (1, 4, 3), (-3, -3, 2)]:
        rod(v, (12, 16, 38), (12 + dx, 16 + dy, 38 + dz), 0.4, MG)
        rod(v, (12 + dx, 16 + dy, 38 + dz), (12 + dx * 1.4, 16 + dy * 1.4, 38 + dz - 2), 0.3, MG)
    for k, (dx, dy, dz) in enumerate([(0, 0, -1), (2, 1, -3), (-2, -1, -2)]):
        T(v, 13 + dx, 17 + dy, 1 + dz + 1, 14 + dx, 18 + dy, 1 + dz + 1, MG)
    # left arm holding a potion
    rod(v, (-8, 6, 24), (-11, 12, 16), 1.2, CL)
    T(v, -12, 11, 13, -10, 13, 16, SK)
    T(v, -12, 11, 9, -10, 13, 12, '#5a4a7a'); v.put(-11, 12, 13, '#8a6a4a'); v.put(-11, 13, 11, '#8a7aa8')
    # bats
    for (x, y, z) in [(-16, 6, 40), (14, -4, 46)]:
        T(v, x, y, z, x + 1, y, z + 1, '#241f2c')
        T(v, x - 3, y, z + 1, x - 1, y, z + 1, '#2e2838'); T(v, x + 2, y, z + 1, x + 4, y, z + 1, '#2e2838')
        v.put(x - 3, y, z + 2, '#2e2838'); v.put(x + 4, y, z + 2, '#2e2838')
    return v

# =============== b06 sand pharaoh ===============
def b06():
    v = V()
    S = ['#b8985e', '#c9ad72', '#d8c08a', '#e6d3a0']
    BD = ['#b0a07c', '#c8b896', '#ddd0b2', '#ece2c8']
    G = ['#b8862e', '#d6a640', '#e8c060']
    LP = ['#1f3560', '#2e4a7a', '#3a5a8e']
    def wrap(x0, y0, z0, x1, y1, z1):
        for z in range(z0, z1 + 1):
            col = BD[(z * 5 + x0) % 4 if z % 3 else 0]
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    v.put(x, y, z, col if R.random() > 0.15 else pick(BD))
    # legs wrapped + sandals
    wrap(-7, -3, 1, -2, 3, 16); wrap(2, -3, 1, 7, 3, 16)
    T(v, -8, -3, 0, -2, 5, 1, S); T(v, 2, -3, 0, 8, 5, 1, S)
    # kilt with gold front panel
    T(v, -9, -4, 14, 9, 4, 21, S)
    T(v, -3, 5, 11, 3, 5, 20, G); T(v, -2, 5, 12, 2, 5, 19, LP)
    for z in (13, 16, 19): T(v, -2, 6, z, 2, 6, z, G[1])
    T(v, -10, -5, 20, 10, 5, 21, G)
    # bandaged torso with sandstone breastplate
    wrap(-8, -4, 22, 8, 4, 32)
    T(v, -7, 5, 23, 7, 5, 29, S)
    for z in range(23, 30, 3): T(v, -7, 5, z, 7, 5, z, S[0])
    # broad collar rows gold/lapis
    for i, z in enumerate(range(29, 34)):
        w = 11 - (z - 29) // 2
        for x in range(-w, w + 1):
            for y in range(-5, 7):
                if abs(x) < w - 2 and -3 < y < 5 and z > 31: continue
                v.put(x, y, z, (G if i % 2 == 0 else LP)[(x + y) % 3 if i % 2 == 0 else 1])
    # shoulders carved sandstone
    MX(v, 10, -4, 27, 14, 4, 32, S)
    MX(v, 10, -4, 33, 13, 3, 33, G)
    # arms wrapped
    wrap(10, -2, 14, 13, 2, 26); wrap(-13, -2, 14, -10, 2, 26)
    T(v, 10, -2, 22, 13, 2, 23, G); T(v, -13, -2, 22, -10, 2, 23, G)
    # hands
    T(v, 10, 1, 12, 13, 4, 15, BD); T(v, -13, -1, 11, -10, 3, 14, BD)
    # loose bandage strips flowing
    for (x, y, z, dx, dy, L) in [(-13, 2, 12, -1, 1, 9), (-11, 3, 11, 0, 1, 6), (13, -2, 12, 1, -1, 5), (-7, 3, 2, -1, 1, 4),
                                 (6, 3, 3, 1, 1, 3), (-9, 4, 22, -1, 1, 8), (9, 4, 22, 1, 1, 6)]:
        for k in range(L):
            v.put(x + dx * (k // 2), y + dy * (k // 3), z - k, BD[2 + (k % 2)])
    # scepter (crook) in right hand
    for z in range(2, 44): v.put(11, 5, z, G[1] if (z // 3) % 2 else LP[1]); v.put(12, 5, z, G[0] if (z // 3) % 2 else LP[0])
    for k, (x, z) in enumerate([(11, 44), (11, 45), (12, 46), (13, 47), (14, 47), (15, 46), (16, 45), (16, 44), (15, 43)]):
        v.put(x, 5, z, G[2]); v.put(x, 4, z, G[1])
    T(v, 10, 4, 41, 13, 6, 42, G[1]); v.put(11, 7, 41, '#2aa898')
    # nemes headdress
    for z in range(33, 45):
        w = 6 if z < 42 else 6 - (z - 41)
        for x in range(-w, w + 1):
            for y in range(-5, 4 + (z < 40)):
                c = (G[1] if (z % 2) else LP[1])
                if abs(x) < w and y < 3 and z < 43: c = c
                v.put(x, y, z, c)
    for s in (-1, 1):  # lappets
        for z in range(25, 37):
            for x in (s * 5, s * 6, s * 7):
                for y in (3, 4, 5): v.put(x, y, z, G[1] if z % 2 else LP[1])
    # cracked gold mask
    T(v, -4, 5, 33, 4, 6, 42, G)
    T(v, -4, 6, 41, 4, 6, 41, G[2])
    T(v, -1, 7, 37, 1, 7, 39, G[0])  # nose
    for x in (-3, -2, 2, 3): v.put(x, 6, 39, '#1a1410'); v.put(x, 6, 38, '#1a1410')
    T(v, -3, 7, 38, -2, 7, 39, '#3ef0e0', True); T(v, 2, 7, 38, 3, 7, 39, '#3ef0e0', True)
    T(v, -3, 6, 40, -2, 6, 40, LP[0]); T(v, 2, 6, 40, 3, 6, 40, LP[0])  # brows
    for (x, z) in [(3, 42), (2, 41), (3, 37), (4, 36), (3, 35), (4, 34), (1, 36)]: v.put(x, 6 + (z < 38), z, '#3a2a18')
    T(v, -1, 6, 34, 1, 6, 35, '#7a4a2a')  # mouth
    T(v, -1, 5, 28, 1, 6, 33, LP[1]); T(v, -1, 6, 29, 1, 6, 29, G[1]); T(v, -1, 6, 31, 1, 6, 31, G[1])  # beard
    # uraeus
    T(v, 0, 6, 43, 0, 6, 46, G[2]); v.put(0, 7, 46, G[2]); v.put(0, 7, 45, '#2aa898')
    # sand swirl particles
    for (x, y, z) in [(-17, 6, 8), (-19, 2, 14), (17, -6, 6), (18, 8, 18), (-15, 10, 3), (16, 10, 30)]:
        v.put(x, y, z, S[3]); v.put(x + 1, y, z, S[2])
    return v

# =============== b07 abyss prismarine beast ===============
def b07():
    v = V()
    P = ['#2f7470', '#3f8f86', '#4fa596', '#5bb5a2']
    D = ['#1d3a38', '#284a46', '#335c56']
    SP = ['#b9c8a8', '#d0dcc0', '#e4ecd4']
    # body: plated block with bevelled edges, brick seams
    for x in range(-14, 15):
        for y in range(-13, 14):
            for z in range(14, 41):
                ex = (abs(x) == 14) + (abs(y) == 13) + (z in (14, 40))
                if ex >= 2: continue
                seam = (x + 15) % 6 == 0 or (y + 14) % 6 == 0 or (z - 14) % 6 == 0
                v.put(x, y, z, pick(D) if seam else pick(P))
    # eye on front (y=13): lid frame, sclera, iris (lantern), pupil
    T(v, -9, 14, 19, 9, 14, 35, D)
    T(v, -8, 14, 20, 8, 14, 34, '#d6e8dc')
    T(v, -7, 14, 21, 7, 14, 33, '#e6f2ea')
    T(v, -4, 15, 23, 4, 15, 31, '#9ff0dc', True)
    T(v, -3, 15, 24, 3, 15, 30, '#d4fff2', True)
    T(v, -1, 16, 24, 1, 16, 30, '#123230')
    v.put(-2, 16, 29, '#ffffff', True)
    T(v, -10, 14, 36, 10, 15, 38, P[1:])  # heavy brow lid
    T(v, -10, 14, 16, 10, 15, 18, P[1:])
    # spikes (bone) on edges and faces
    def spike(x, y, z, dx, dy, dz, L):
        for k in range(L):
            v.put(x + dx * k, y + dy * k, z + dz * k, SP[min(2, k * 3 // L)])
            if k < L // 2:
                for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                    if (dx, dy, dz) != o: v.put(x + dx * k + o[0] * (dx == 0), y + dy * k + o[1] * (dy == 0), z + dz * k + o[2] * (dz == 0), SP[0])
    for (x, y) in [(-12, -11), (12, -11), (-12, 11), (12, 11), (0, 0), (-7, -6), (7, 5)]:
        spike(x, y, 41, 0, 0, 1, 7 if (x, y) != (0, 0) else 9)
    for (y, z) in [(-8, 34), (6, 34), (-1, 26), (-8, 20), (6, 20)]:
        spike(15, y, z, 1, 0, 0, 6); spike(-15, y, z, -1, 0, 0, 6)
    for (x, z) in [(-12, 26), (12, 26), (-12, 38), (12, 38)]:
        spike(x, 14, z, 0, 1, 0, 5)
    # sea lantern nodes on top
    for (x, y) in [(-6, 6), (6, -6), (-6, -6), (6, 6)]:
        T(v, x, y, 41, x + 1, y + 1, 41, '#bff7ea', True)
    # 6 tentacles, multi-jointed, curling
    import cmath
    for i in range(6):
        a = math.radians(i * 60 + 30)
        ca, sa = math.cos(a), math.sin(a)
        r0 = 10
        pts = [(r0 * ca, r0 * sa, 14), (17 * ca, 17 * sa, 8), (24 * ca, 24 * sa, 4), (29 * ca, 29 * sa, 4), (31 * ca, 31 * sa, 9), (29 * ca, 29 * sa, 12)]
        for j in range(len(pts) - 1):
            r = 2.2 - j * 0.38
            rod(v, pts[j], pts[j + 1], max(0.4, r), P if j < 2 else D)
            jx, jy, jz = pts[j + 1]
            if j < 3: v.put(jx, jy, jz + int(r) + 1, SP[1])
        v.put(pts[-1][0], pts[-1][1], pts[-1][2] + 1, '#9ff0dc', True)
    # tail at back
    tp = [(0, -13, 26), (0, -20, 30), (0, -26, 36), (0, -30, 43)]
    for j in range(3): rod(v, tp[j], tp[j + 1], 2.4 - j * 0.6, P)
    for k in range(7):
        for x in range(-k // 2 - 1, k // 2 + 2): v.put(x, -31 - (k // 3), 42 + k, SP[1] if abs(x) < k // 2 else SP[0])
    # bubbles
    for (x, y, z) in [(-18, 16, 40), (-17, 18, 46), (18, 14, 44), (-10, 20, 50)]: v.put(x, y, z, '#cfeee6')
    return v

# =============== b08 mine lantern wraith ===============
def b08():
    v = V()
    CL = ['#1e2630', '#26303c', '#34404e', '#45566a']
    EDGE = ['#5a6f84', '#7a96aa', '#9ab8c8']
    RU = ['#6e4426', '#8a5a32', '#a06a3a', '#b87a44']
    IR = ['#24232a', '#33323a', '#44434c']
    SOUL = '#5ef0ff'
    # tattered cloak, wide at shoulders, tapering down to tails
    for z in range(2, 32):
        f = (z - 2) / 30
        wx = round(4 + 8 * f ** 0.8); wy = round(3 + 3 * f)
        for x in range(-wx, wx + 1):
            for y in range(-wy, wy + 1):
                if z < 16:
                    # torn strands
                    strand = (x + 20) % 3 != 1
                    L = 2 + ((x * 7 + y * 3) % 11)
                    if not strand and z < 12: continue
                    if z < 16 - L: continue
                if abs(x) == wx and R.random() < 0.3 and z < 24: continue
                c = pick(CL)
                if z < 7: c = EDGE[(z + x) % 3]
                v.put(x, y, z, c)
    # soul-tinted tips under strands
    for (x, y, z) in list(v.v):
        if (x, y, z - 1) not in v.v and z < 16 and R.random() < 0.6: v.put(x, y, z, EDGE[1])
    # shoulders hunched & hood
    T(v, -12, -6, 30, 12, 6, 33, CL)
    T(v, -6, -6, 33, 6, 6, 41, CL)
    T(v, -5, 6, 34, 5, 7, 41, CL[2:])
    T(v, -4, 7, 34, 4, 7, 39, '#0a0d12')
    T(v, -3, 6, 35, 3, 6, 38, '#06080c')
    for x in (-3, -2, 2, 3): v.put(x, 7, 37, '#8ff6ff' if abs(x) == 2 else SOUL, True)
    # rusty miner helmet
    T(v, -8, -7, 41, 8, 9, 41, RU)
    T(v, -6, -6, 42, 6, 6, 45, RU)
    T(v, -5, -5, 46, 5, 5, 46, RU)
    T(v, -1, -6, 46, 1, 6, 47, RU[2:])  # ridge
    for (x, y, z) in [(-4, 6, 44), (3, 2, 46), (-6, -2, 43), (5, -4, 42)]: v.put(x, y, z, '#3e5a4a')  # verdigris rust spots
    T(v, -2, 7, 42, 2, 9, 45, IR)  # headlamp (dead, cracked)
    T(v, -1, 10, 43, 1, 10, 44, '#5a5640'); v.put(0, 10, 44, '#8a8460')
    # right arm: bony hand holding soul lantern on chain
    rod(v, (11, 2, 30), (14, 8, 26), 1.6, CL)
    T(v, 13, 8, 24, 15, 10, 26, '#b8c0c0')
    for z in range(17, 24): v.put(14, 9, z, IR[2] if z % 2 else IR[0])
    T(v, 11, 6, 7, 17, 12, 8, IR); T(v, 12, 7, 16, 16, 11, 16, IR); T(v, 13, 8, 17, 15, 10, 17, IR[2])
    for (x, y) in [(11, 6), (17, 6), (11, 12), (17, 12)]: T(v, x, y, 9, x, y, 15, IR[1])
    T(v, 12, 7, 9, 16, 11, 15, '#2ab8c8', True)
    T(v, 13, 8, 10, 15, 12, 14, SOUL, True)
    T(v, 14, 12, 11, 14, 12, 13, '#d0ffff', True)
    T(v, 11, 6, 15, 17, 12, 15, IR[0]); T(v, 11, 6, 9, 17, 6, 9, IR[0])
    # left arm with rusty pickaxe raised
    rod(v, (-11, 2, 30), (-14, 6, 34), 1.6, CL)
    T(v, -16, 5, 33, -13, 8, 36, '#b8c0c0')
    rod(v, (-20, 6, 18), (-12, 7, 44), 0.6, ['#4a3426', '#5a3e2c'])
    hd = [(-26, 7, 37), (-23, 7, 41), (-19, 7, 43), (-14, 7, 44), (-10, 7, 43), (-6, 7, 41), (-3, 7, 38)]
    for a, b in zip(hd, hd[1:]): rod(v, a, b, 0.9, RU)
    v.put(-26, 7, 36, RU[0]); v.put(-3, 7, 37, RU[0])
    # soul wisps
    for (x, y, z) in [(-6, 10, 4), (5, 9, 1), (18, 14, 4), (-10, 8, 12), (9, 13, 18)]: v.put(x, y, z, '#8ff6ff', True)
    return v

# =============== b09 storm colossus ===============
def b09():
    v = V()
    CU = ['#3a7a66', '#4a8f78', '#5aa38a', '#6cb79c']
    RAW = ['#a86040', '#c07a4e', '#d8956a']
    DK = '#22403a'
    EM = '#cfefff'
    def plate(x0, y0, z0, x1, y1, z1, rust=40):
        T(v, x0, y0, z0, x1, y1, z1, CU)
        for _ in range((x1 - x0 + 1) * (z1 - z0 + 1) // rust):
            v.put(R.randint(x0, x1), y1, R.randint(z0, z1), RAW[0])
        T(v, x0, y1, z1, x1, y1, z1, CU[3])  # bright plate lip
    # legs with knee glow seam, wide gap between
    for s in (-1, 1):
        x0, x1 = (4, 11) if s > 0 else (-11, -4)
        plate(x0 - 1, -5, 0, x1 + 1, 8, 4)
        T(v, x0 - 1, 8, 0, x1 + 1, 8, 1, RAW)
        plate(x0, -4, 5, x1, 4, 12)
        plate(x0 - 1, -5, 13, x1 + 1, 5, 20)
        T(v, x0 + 1, 5, 12, x1 - 1, 5, 12, EM, True)
    plate(-12, -6, 20, 12, 5, 24)                   # hips
    T(v, -3, 6, 20, 3, 6, 24, RAW)                  # belt buckle
    # torso: narrow waist -> broad chest
    for z in range(25, 44):
        w = 10 + (z - 25) * 5 // 18
        plate(-w, -7, z, w, 6 + (z > 31), z, rust=60)
    for z in (31,):
        for x in range(-11, 12): v.put(x, 8, z, DK)
    for z in range(32, 43): v.put(0, 8, z, DK)
    T(v, -9, 8, 35, -2, 8, 35, EM, True); T(v, 2, 8, 35, 9, 8, 35, EM, True)
    T(v, -3, 9, 37, 3, 9, 41, CU[2:]); T(v, -1, 10, 38, 1, 10, 40, EM, True)   # chest core plate
    # shoulders: stepped copper pauldrons, clear of the torso
    for s in (-1, 1):
        x0, x1 = (16, 27) if s > 0 else (-27, -16)
        plate(x0, -8, 40, x1, 8, 47)
        plate(x0 + s * 1 if s > 0 else x0, -7, 37, x1 if s > 0 else x1 - 1, 7, 39)
        T(v, x0, 9, 43, x1, 9, 43, DK); T(v, x0 + 2, 9, 43, x1 - 2, 9, 43, EM, True)
    # lightning-rod horns, tall, with side prongs
    for s in (-1, 1):
        X = s * 22
        T(v, X - 2, -2, 48, X + 2, 2, 49, RAW)
        for z in range(50, 63):
            T(v, X, 0, z, X + s, 1, z, RAW[1] if z % 4 else RAW[2])
        for (dz, L) in [(53, 3), (58, 3)]:
            for k in range(L):
                v.put(X + s * (k + 2), 0, dz + k, RAW[1]); v.put(X - s * (k + 1), 0, dz + k + 1, RAW[0])
        T(v, X, 0, 63, X + s, 1, 64, '#e8fbff', True)
        # small zigzag discharge
        pts = [(X, 1, 65), (X + s * 2, 1, 67), (X + s, 1, 69)]
        for p, q in zip(pts, pts[1:]): v.line(p, q, '#e8fbff', True)
    # arms hanging, separated from torso, huge fists
    for s in (-1, 1):
        x0, x1 = (18, 25) if s > 0 else (-25, -18)
        plate(x0, -5, 24, x1, 4, 37)
        T(v, x0, 5, 30, x1, 5, 30, DK); T(v, x0 + 1, 5, 30, x1 - 1, 5, 30, EM, True)
        plate(x0 - 1, -6, 12, x1 + 1, 6, 23)
        T(v, x0 - 1, -6, 12, x1 + 1, 7, 13, RAW)
        plate(x0 - 1, -5, 3, x1 + 1, 7, 11)
        for k in range(3): T(v, x0 + k * 3, 8, 4, x0 + k * 3 + 1, 8, 9, RAW)
    # helmed head
    plate(-5, -4, 44, 5, 5, 53)
    T(v, -6, -5, 44, 6, 6, 45, CU[:2])
    T(v, -4, 6, 48, 4, 6, 49, DK); T(v, -3, 6, 48, -1, 6, 48, EM, True); T(v, 1, 6, 48, 3, 6, 48, EM, True)
    T(v, -1, -5, 54, 1, 6, 56, RAW); T(v, -1, 7, 52, 1, 7, 55, RAW)   # crest
    # storm sparks
    for (x, y, z) in [(-30, 4, 40), (31, 2, 30), (-28, 8, 22), (14, 12, 52)]: v.put(x, y, z, '#e8fbff', True)
    return v

# =============== b10 ancient skeleton lord ===============
def b10():
    v = V()
    DS = ['#2a2a32', '#36363f', '#44444e', '#52525c']
    BN = ['#b8ab8c', '#cfc2a4', '#e2d8c0']
    IRN = ['#1a181e', '#26242c', '#34313a']
    SC = ['#0c3236', '#104046', '#145058']
    SOUL = '#5ef0ff'
    # armored boots + bone shins
    T(v, -8, -3, 0, -2, 5, 2, DS); T(v, 2, -3, 0, 8, 5, 2, DS)
    MX(v, 2, -3, 3, 7, 3, 10, DS)
    for s in (-1, 1):
        T(v, min(s * 3, s * 6), 4, 7, max(s * 3, s * 6), 4, 9, BN[1])  # bone knee caps
        T(v, min(s * 4, s * 5), -1, 11, max(s * 4, s * 5), 1, 18, BN)  # femur
        T(v, min(s * 3, s * 6), 0, 10, max(s * 3, s * 6), 1, 11, BN[2])
    # tattered sculk loincloth
    for x in range(-6, 7):
        L = 6 + (x * 5 % 4)
        for k in range(L): v.put(x, 4, 18 - k, pick(SC))
    T(v, -7, -3, 17, 7, 3, 20, BN)  # pelvis
    # spine + ribcage (front), deepslate side plates
    T(v, -1, -2, 20, 1, 0, 34, BN)
    T(v, -9, -4, 21, -6, 4, 34, DS); T(v, 6, -4, 21, 9, 4, 34, DS)
    T(v, -6, -4, 21, 6, -3, 34, DS)
    for z in (24, 27, 30, 33):
        for x in range(-6, 7):
            w = 6 - (z == 24)
            if abs(x) <= w:
                y = 4 - (abs(x) > 4)
                v.put(x, y, z, pick(BN)); v.put(x, y - 1, z, BN[0])
    T(v, -1, 1, 22, 1, 4, 34, BN[1])  # sternum
    blob(v, 0, 0, 27, 3, 2.5, 3, ['#1fa8b8', SOUL], True)  # soul core inside cage
    # pauldrons deepslate with bone horns
    MX(v, 9, -5, 31, 16, 5, 36, DS)
    MX(v, 10, -4, 28, 15, 4, 30, DS)
    for s in (-1, 1):
        for k, (x, z) in enumerate([(13, 37), (14, 38), (15, 39), (17, 40), (18, 42), (19, 44), (19, 46)]):
            v.put(s * x, 0, z, BN[2 if k > 4 else 1]); v.put(s * x, 1, z, BN[0])
            if k < 3: v.put(s * x, -1, z, BN[0])
    # arms: bone with deepslate vambraces
    for s in (-1, 1):
        T(v, min(s * 11, s * 13), -1, 22, max(s * 11, s * 13), 1, 28, BN)
        T(v, min(s * 10, s * 14), -2, 13, max(s * 10, s * 14), 2, 21, DS)
    T(v, 10, 0, 10, 14, 3, 13, BN)   # right hand
    T(v, -14, -1, 10, -10, 2, 13, BN)
    for x in (-13, -11): T(v, x, 3, 8, x, 3, 10, BN[2])  # claw fingers
    # skull
    T(v, -5, -4, 35, 5, 5, 44, BN)
    T(v, -4, -3, 45, 4, 4, 45, BN)
    T(v, -4, 6, 39, -1, 6, 41, '#101014'); T(v, 1, 6, 39, 4, 6, 41, '#101014')
    for x in (-3, -2, 2, 3): v.put(x, 6, 40, SOUL if abs(x) == 2 else '#2ab8c8', True)
    T(v, -1, 6, 37, 1, 6, 37, '#101014'); v.put(0, 6, 38, '#101014')
    T(v, -4, 4, 32, 4, 6, 35, BN)    # jaw
    for x in range(-4, 5): v.put(x, 6, 35, '#101014' if x % 2 else BN[2])
    for (x, z) in [(4, 43), (3, 42), (4, 41)]: v.put(x, 6, z, '#6a604c')  # crack
    # floating black iron crown
    for z in (47, 48):
        for x in range(-6, 7):
            for y in (-5, 6): v.put(x, y, z, pick(IRN))
        for y in range(-5, 7):
            for x in (-6, 6): v.put(x, y, z, pick(IRN))
    for (x, y, h) in [(-6, 6, 4), (-3, 6, 3), (0, 6, 6), (3, 6, 3), (6, 6, 4), (6, 0, 4), (-6, 0, 4), (0, -5, 4), (6, -5, 3), (-6, -5, 3)]:
        for k in range(h): v.put(x, y, 49 + k, IRN[2] if k < h - 1 else IRN[1])
    T(v, -1, 7, 47, 1, 7, 49, IRN[1]); v.put(0, 7, 48, SOUL, True); v.put(0, 6, 55, SOUL, True)
    # staff with soul gem in right hand + linking beams
    for z in range(0, 46):
        v.put(12, 4, z, BN[1] if z % 6 else DS[3]); v.put(13, 4, z, BN[0] if z % 6 else DS[2])
    for k, (x, z) in enumerate([(10, 46), (9, 48), (10, 50), (15, 46), (16, 48), (15, 50)]): v.put(x, 4, z, BN[2])
    T(v, 11, 3, 46, 14, 5, 49, DS)
    T(v, 12, 4, 50, 13, 5, 52, SOUL, True)
    for (q) in [(30, 18, 30), (32, -6, 40)]:
        p = (13, 5, 51); n = 16
        for i in range(2, n):
            f = i / n
            if i % 2: v.put(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f, '#8ff6ff', True)
    return v

# =============== b11 red moon night hunter ===============
def b11():
    v = V()
    CT = ['#3e0e16', '#521620', '#661e28', '#7a2a30']
    LT = ['#1a1418', '#241c22', '#30262c']
    HT = ['#16121a', '#201a24', '#2a2230']
    ST = ['#7a7a88', '#9a9aa8', '#c0c0cc']
    CR = '#e83a50'
    # boots + trousers
    T(v, -5, -2, 0, -2, 4, 6, LT); T(v, 2, -2, 0, 5, 4, 6, LT)
    T(v, -5, -1, 7, -2, 2, 18, HT); T(v, 2, -1, 7, 5, 2, 18, HT)
    for s in (-1, 1): T(v, min(s * 2, s * 5), 3, 5, max(s * 2, s * 5), 3, 6, '#6a6a70')  # buckles
    # long tattered coat, open at front, flaring at hem
    for z in range(4, 34):
        f = (z - 4) / 30
        wx = round(10 - 3 * f); y0 = -5 - round(3 * (1 - f)); y1 = 4 + round(1 - f)
        for x in range(-wx, wx + 1):
            for y in range(y0, y1 + 1):
                if y == y1 and abs(x) < 3 and z < 30: continue          # open front
                if z < 12:
                    L = (x * 7 + y * 13) % 9
                    if z < 4 + L and (abs(x) == wx or y <= y0 + 1 or y == y1): continue
                    if abs(x) < wx - 1 and y0 + 1 < y < y1: continue     # hollow inside skirt
                v.put(x, y, z, pick(CT))
    T(v, -2, 4, 19, 2, 4, 30, LT)  # vest under coat
    for z in (21, 24, 27): v.put(0, 5, z, '#8a7a5a')
    T(v, -8, -4, 18, 8, 4, 19, LT); v.put(0, 5, 18, '#8a7a5a')  # belt
    # high upturned collar
    for z in range(31, 39):
        for x in range(-6, 7):
            for y in range(-5, 6):
                if abs(x) == 6 or y == -5 or (y == 5 and abs(x) >= 3): v.put(x, y, z, pick(CT))
    # head + scarf mask
    T(v, -3, -3, 33, 3, 4, 40, '#c8b8b4')
    T(v, -3, 4, 33, 3, 5, 36, CT[1:])
    T(v, -3, 5, 37, 3, 5, 39, '#1a1014')
    for x in (-2, -1, 1, 2): v.put(x, 5, 38, '#ff5a6a' if abs(x) == 1 else CR, True)
    # wide-brim hat
    for x in range(-12, 13):
        for y in range(-11, 12):
            if abs(x) + abs(y) * 0.8 < 19 and x * x + y * y < 150: v.put(x, y, 41 + (abs(x) > 9 or abs(y) > 9), pick(HT))
    T(v, -5, -5, 42, 5, 5, 43, '#5a1620')
    T(v, -5, -5, 44, 5, 5, 46, HT)
    T(v, -4, -4, 47, 4, 4, 47, HT)
    T(v, -1, -4, 47, 1, 4, 47, HT[0])  # crease
    for (x, y, z) in [(6, 3, 44), (7, 2, 45), (7, 1, 46), (8, 1, 47), (8, 0, 48)]: v.put(x, y, z, '#c8a8a0')  # feather
    # cape shoulders
    MX(v, 6, -5, 30, 10, 4, 33, CT)
    # right arm extended holding scythe-blade
    rod(v, (9, 0, 30), (14, 6, 24), 1.5, CT)
    T(v, 13, 5, 21, 16, 8, 24, LT)
    for z in range(12, 30): v.put(15, 7, z, '#2a2024' if z % 3 else '#5a4a40')
    # curved blade arc
    cx, cz, r1, r2 = 15, 18, 15, 12
    for a in range(0, 150, 2):
        t = math.radians(a + 25)
        for rr in range(r2, r1 + 1):
            x = cx + rr * math.cos(t) * 1.0; z = 30 + rr * math.sin(t) * 0.75 - 2
            if x < 16: continue
            c = ST[2] if rr == r1 else (ST[0] if rr == r2 else ST[1])
            v.put(x, 7, z, c); v.put(x, 8, z, c)
            if rr == r1 and a % 4 == 0: v.put(x, 8, z, CR, True)
    # crimson trail (translucent arc)
    for a in range(0, 170, 2):
        t = math.radians(a + 20)
        for rr in (17, 18):
            x = 15 + rr * math.cos(t); z = 28 + rr * math.sin(t) * 0.75
            if x < 16: continue
            v.put(x, 10, z, '#e83a50', True, 150 if rr == 17 else 90)
    # left arm low with claw glove
    rod(v, (-9, 0, 30), (-12, 4, 18), 1.5, CT)
    T(v, -13, 3, 14, -11, 6, 17, LT)
    for x in (-13, -11): T(v, x, 6, 11, x, 6, 13, ST[2])
    # blood moon droplets
    for (x, y, z) in [(-16, 8, 20), (-15, 10, 8), (20, 12, 6)]: v.put(x, y, z, '#a8202e')
    return v

# =============== b12 nebula & eclipse twins ===============
def twin(v, ox, oy, A, TRIM, GEM, GEMHI, mirror, halo):
    s = mirror
    def P(x0, y0, z0, x1, y1, z1, pal, e=False):
        T(v, ox + s * x0, oy + y0, z0, ox + s * x1, oy + y1, z1, pal, e)
    P(-6, -3, 0, -2, 5, 2, A); P(2, -3, 0, 6, 5, 2, A)
    P(-5, -2, 3, -2, 2, 15, A); P(2, -2, 3, 5, 2, 15, A)
    P(-5, 3, 8, -2, 3, 9, TRIM); P(2, 3, 8, 5, 3, 9, TRIM)
    P(-7, -3, 14, 7, 3, 18, A)                                     # hip/tasset
    for x in range(-7, 8, 2): P(x, 4, 11, x, 4, 17, TRIM if x % 4 == 1 else A[1:])
    P(-8, -4, 18, 8, 4, 30, A)
    P(-6, 5, 20, 6, 5, 29, A[2:])
    P(-1, 6, 22, 1, 6, 27, TRIM); P(0, 7, 24, 0, 7, 25, GEM, True)
    P(-12, -5, 27, -8, 5, 32, A); P(8, -5, 27, 12, 5, 32, A)       # pauldrons
    P(-12, 6, 28, -8, 6, 31, TRIM); P(8, 6, 28, 12, 6, 31, TRIM)
    P(-11, -2, 15, -9, 2, 26, A); P(9, -2, 15, 11, 2, 26, A)       # arms
    P(-12, -1, 12, -9, 3, 15, A[1:]); P(9, -1, 12, 12, 3, 15, A[1:])
    # helm
    P(-4, -3, 31, 4, 4, 39, A)
    P(-3, 5, 34, 3, 5, 37, A[1:])
    P(-3, 5, 35, 3, 5, 35, GEM, True)
    P(-1, -3, 40, 1, 4, 41, TRIM)
    for k, (x, z) in enumerate([(4, 39), (5, 40), (6, 42), (7, 44), (7, 46)]):  # single swept horn (mirrored pair)
        P(x, 0, z, x, 1, z, TRIM); P(-x, 0, z, -x, 1, z, A)
    # weapon: long lance in outer hand
    for z in range(0, 48): P(11, 4, z, 11, 4, z, TRIM if z % 8 == 0 else A[2])
    for k in range(6): P(11, 4, 48 + k, 11, 4, 48 + k, GEMHI, True) if k > 3 else P(10, 4, 48 + k, 12, 4, 48 + k, A[3])
    # halo disc behind head
    for x in range(-9, 10):
        for z in range(-9, 10):
            r = math.hypot(x, z)
            X = ox + s * x; Y = oy - 6; Z = 36 + z
            if halo == 'neb':
                if 7.2 <= r <= 8.6: v.put(X, Y, Z, TRIM if (x + z) % 5 else GEMHI, (x + z) % 5 == 0)
            else:
                if r < 7.2: v.put(X, Y, Z, '#07050c')
                elif r <= 8.4:
                    on = (x * 0.7 - z * 0.7) > 2
                    v.put(X, Y, Z, GEMHI if on else '#2a1a10', on)

def b12():
    v = V()
    SIL = ['#8c8ea6', '#a8aac0', '#c6c8da', '#e2e4f0']
    OB = ['#120c1a', '#1a1324', '#231a30', '#2d2240']
    # Nebula (silver) front-left, Eclipse (obsidian) back-right, placed along screen-horizontal
    twin(v, -15, 15, SIL, '#9a7ec8', '#c89ef0', '#f0d6ff', 1, 'neb')
    twin(v, 15, -15, OB, '#c89a3e', '#ffb050', '#ffd890', -1, 'ecl')
    # star motes / nebula dust
    for (x, y, z) in [(-30, 20, 30), (-26, 26, 44), (-32, 14, 12), (30, -20, 34), (28, -26, 14), (0, 0, 50)]:
        v.put(x, y, z, '#e6d6ff' if x < 0 else '#ffd890', True)
    return v

MODELS = {'b01': (b01, 'iso'), 'b02': (b02, 'iso'), 'b03': (b03, 'iso'), 'b04': (b04, 'iso'),
          'b05': (b05, 'iso'), 'b06': (b06, 'iso'), 'b07': (b07, 'iso'), 'b08': (b08, 'iso'),
          'b09': (b09, 'iso'), 'b10': (b10, 'iso'), 'b11': (b11, 'iso'), 'b12': (b12, 'iso')}

def cell(im, Wc=640, Hc=520):
    f = min((Wc - 20) / im.width, (Hc - 20) / im.height)
    im2 = im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.NEAREST)
    c = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); c.paste(im2, ((Wc - im2.width) // 2, (Hc - im2.height) // 2), im2)
    return c, f

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:] or list(MODELS)
    cells = {}
    for k in MODELS:
        p = os.path.join(OUT, k + '.png')
        if k in only:
            R.seed(hash(k) % 1000 if False else int(k[1:]) * 31)
            fn, mode = MODELS[k]; v = fn()
            im = v.render(scale=1) if mode == 'iso' else v.render_front(scale=1)
            c, f = cell(im); c.save(p)
            zs = [q[2] for q in v.v]
            print(k, 'vox', len(v.v), 'h', max(zs) - min(zs) + 1, 'emis %.1f%%' % (100 * emi_ratio(v)), 'scale %.2f' % f)
        cells[k] = Image.open(p) if os.path.exists(p) else None
    sh = Image.new('RGBA', (640 * 4, 520 * 3), (28, 30, 42, 255))
    for i, k in enumerate(MODELS):
        if cells[k] is not None: sh.paste(cells[k], ((i % 4) * 640, (i // 4) * 520), cells[k])
    sh.save(os.path.join(OUT, 'sheet.png'))
