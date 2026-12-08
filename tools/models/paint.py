"""손그림풍 픽셀 칠하기 도구: 색 단계(hue-shift), 노이즈, 셀(돌 조각), 면 음영.

재질 = 함수 mat(t) → ((r,g,b), 발광여부) 또는 None(투명). t 는 vox.Texel.
모든 무늬는 작성 좌표(t.p) 기준이라 붙어 있는 큐브끼리 무늬가 이어짐.
"""
import colorsys
import math


def hx(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def ramp(base, n=5, spread=0.17, hue=0.05, sat=0.12):
    """어두움→밝음 n단계. 어두운 쪽은 보라(0.72), 밝은 쪽은 노랑(0.15) 쪽으로 색을 틂."""
    r, g, b = (c / 255 for c in hx(base))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    out = []
    for k in range(n):
        t = (k - (n - 1) / 2) / ((n - 1) / 2)
        L = min(0.94, max(0.04, l + t * spread))
        target = 0.15 if t > 0 else 0.72
        dh = (target - h + 0.5) % 1 - 0.5
        H = (h + max(-hue, min(hue, dh)) * abs(t)) % 1
        S = min(1, max(0, s * (1 + sat * (-t if t > 0 else -t * 0.5))))
        out.append(tuple(int(round(c * 255)) for c in colorsys.hls_to_rgb(H, L, S)))
    return out


def pick(r, level):
    """level 0 = 가운데 단계. 정수로 반올림해서 고름 (부드러운 그라데이션 금지)."""
    i = int(math.floor(len(r) // 2 + level + 0.5))
    return r[max(0, min(len(r) - 1, i))]


def h3(x, y, z, seed=0):
    n = (int(math.floor(x)) * 73856093 ^ int(math.floor(y)) * 19349663 ^ int(math.floor(z)) * 83492791 ^ (seed * 2654435761)) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def vnoise(p, scale, seed=0):
    x, y, z = p[0] / scale, p[1] / scale, p[2] / scale
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    v = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                v += w * h3(ix + dx, iy + dy, iz + dz, seed)
    return v


def cells(p, size, seed=0):
    """3D 보로노이: (가장 가까운 거리, 두 번째 거리, 셀 id)."""
    x, y, z = p[0] / size, p[1] / size, p[2] / size
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    best = [(9e9, 0), (9e9, 0)]
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                cx, cy, cz = ix + dx, iy + dy, iz + dz
                jx = cx + h3(cx, cy, cz, seed)
                jy = cy + h3(cx, cy, cz, seed + 1)
                jz = cz + h3(cx, cy, cz, seed + 2)
                d = math.sqrt((x - jx) ** 2 + (y - jy) ** 2 + (z - jz) ** 2) * size
                cid = h3(cx, cy, cz, seed + 3)
                if d < best[0][0]:
                    best = [(d, cid), best[0]]
                elif d < best[1][0]:
                    best[1] = (d, cid)
    return best[0][0], best[1][0], best[0][1]


def tex_jitter(t, seed=0, amt=0.35):
    """텍셀 하나하나 살짝 다른 밝기 (붓 자국)."""
    return (h3(t.p[0] * 1.01 + 0.3, t.p[1] * 1.01 + 0.3, t.p[2] * 1.01 + 0.3, seed) - 0.5) * 2 * amt


def form(t, rim=0.7, foot=0.6, edge=0.35):
    """면 음영: 윗면 밝게, 아랫면 어둡게, 옆면은 위 테두리 하이라이트 + 아래 테두리 그림자."""
    if t.face == 'top':
        return 0.9
    if t.face == 'bottom':
        return -1.2
    lv = 0
    if t.fh > 2:
        if t.fy == 0:
            lv += rim
        elif t.fy == t.fh - 1:
            lv -= foot
    if t.fw > 3 and (t.fx == 0 or t.fx == t.fw - 1):
        lv -= edge
    return lv


def ao(t, y_ground=0, height=10, amt=0.8):
    """바닥에 가까울수록 어둡게."""
    return -amt * max(0.0, 1 - (t.p[1] - y_ground) / height)


def flat(color, level=0, glow=False, jitter=0.3, seed=0, rim=0.7):
    r = ramp(color) if isinstance(color, str) else color

    def m(t):
        return pick(r, level + form(t, rim) + tex_jitter(t, seed, jitter)), glow
    return m


def with_decal(base, fn):
    """fn(t) 가 (rgb, glow) 를 주면 그걸, None 이면 base."""
    def m(t):
        d = fn(t)
        return d if d is not None else base(t)
    return m
