"""여러 모델이 같이 쓰는 재질·뼈대 도우미. 재질은 mat(t) → ((r,g,b), 발광) 또는 None(투명)."""
import math

from paint import ramp, pick, form, tex_jitter, vnoise, h3, cells


def R(c):
    return ramp(c) if isinstance(c, str) else c


def plain(c, lv=0, glow=False, j=0.25, seed=0):
    r = R(c)
    return lambda t: (pick(r, lv + form(t, 0.7, 0.6, 0.3) + tex_jitter(t, seed, j)), glow)


def plate(c, seed=0, rivet=True, lv=0):
    """금속 판: 테두리 밝게, 가운데 살짝 얼룩, 모서리 리벳."""
    r = R(c)

    def m(t):
        x = lv + form(t, 1.0, 0.8, 0.6) + tex_jitter(t, seed, 0.15) + (vnoise(t.p, 4, seed) - 0.5) * 0.6
        if rivet and t.face not in ('top', 'bottom') and t.fw > 4 and t.fh > 4 and t.fx in (1, t.fw - 2) and t.fy in (1, t.fh - 2):
            x += 1.3
        return pick(r, x), False
    return m


def rock(c, seed=0, cell=4.0, lv=0):
    """돌·현무암·심층암: 셀 조각 + 어두운 틈."""
    r = R(c)

    def m(t):
        d1, d2, cid = cells(t.p, cell, seed)
        if d2 - d1 < 0.8:
            return pick(r, lv - 1.8), False
        return pick(r, lv + (cid - 0.5) * 0.9 + (0.6 - d1 / cell) * 0.8 + form(t, 0.6, 0.6, 0.3) + tex_jitter(t, seed, 0.2)), False
    return m


def seams(base, glow_c, seed=0, amount=0.5, cell=4.0):
    """돌 틈 일부가 빛남 (용암·균열·번개). amount: 빛나는 틈 비율."""
    g = R(glow_c)

    def m(t):
        d1, d2, cid = cells(t.p, cell, seed)
        if d2 - d1 < 0.8 and t.face != 'bottom' and vnoise(t.p, 6, seed + 5) < amount:
            return pick(g, 0.8 - (d2 - d1)), True
        return base(t)
    return m


def cloth(c, seed=0, ragged=False, lv=0):
    """천·망토: 세로 주름, 아래로 갈수록 어둡게, ragged 면 밑단이 찢어짐."""
    r = R(c)

    def m(t):
        if ragged and t.face not in ('top', 'bottom') and t.fy == t.fh - 1 and h3(t.p[0] + t.p[2], 0, 0, seed) > 0.45:
            return None
        a = t.p[2] if t.face in ('west', 'east') else t.p[0]
        x = lv + 0.6 * math.sin(a * 1.1 + seed) + form(t, 0.5, 0.5, 0.2) + tex_jitter(t, seed, 0.2)
        if t.face not in ('top', 'bottom'):
            x -= 0.7 * t.fy / max(1, t.fh)
        return pick(r, x), False
    return m


def bone(c='#d9d0b4', seed=0):
    r = R(c)

    def m(t):
        x = form(t, 0.6, 0.6, 0.4) + tex_jitter(t, seed, 0.2)
        if abs(vnoise(t.p, 3, seed) - 0.5) < 0.04:
            x -= 1.3
        return pick(r, x), False
    return m


def wood(c='#6b4a2f', seed=0):
    r = R(c)

    def m(t):
        a = t.p[0] + t.p[2]
        x = form(t, 0.5, 0.5, 0.3) + (0.6 if math.floor(a * 0.7 + h3(t.p[1] // 3, 0, 0, seed) * 3) % 3 == 0 else -0.2) + tex_jitter(t, seed, 0.25)
        return pick(r, x), False
    return m


def glow(c, lv=0.6):
    """전부 발광: 가운데 밝게, 테두리 어둡게."""
    r = R(c)

    def m(t):
        if t.face == 'bottom':
            return pick(r, lv - 1.2), True
        cx, cy = (t.fw - 1) / 2, (t.fh - 1) / 2
        d = max(abs(t.fx - cx) / max(1, cx), abs(t.fy - cy) / max(1, cy)) if t.fw > 1 and t.fh > 1 else 0
        return pick(r, lv + 0.9 - 1.6 * d), True
    return m


def trim(base, c, top=True, bottom=True):
    """옆면 위·아래 한 줄을 다른 색(금테 등)으로."""
    r = R(c)

    def m(t):
        if t.face not in ('top', 'bottom') and ((top and t.fy == 0) or (bottom and t.fy == t.fh - 1)):
            return pick(r, 0.4 + (0.6 if t.fx % 3 == 0 else 0)), False
        return base(t)
    return m


def stripes(base, c, period=3, axis=1):
    """가로(axis=1)나 세로 줄무늬 (파라오 두건 등)."""
    r = R(c)

    def m(t):
        if t.face != 'bottom' and math.floor(t.p[axis]) % period == 0:
            return pick(r, form(t, 0.5, 0.5, 0.2)), False
        return base(t)
    return m


def face(base, eyes, mouth=None):
    """앞면 얼굴. eyes: [(fx, fy, w, h, color_ramp, 발광)] 를 면 가운데 기준 좌우 대칭으로. fx = 가운데에서 눈 안쪽 끝까지 칸 수."""
    def m(t):
        if t.face == 'front':
            cx = t.fw / 2
            for ex, ey, w, h, c, lit in eyes:
                if ey <= t.fy < ey + h and (cx + ex <= t.fx < cx + ex + w or cx - ex - w <= t.fx < cx - ex):
                    return pick(R(c), 0.8 if t.fy == ey else 0.2), lit
            if mouth and mouth[1] <= t.fy < mouth[1] + mouth[3] and abs(t.fx + 0.5 - cx) <= mouth[0] / 2:
                return pick(R(mouth[2]), -1.5), False
        return base(t)
    return m


def ru(v, u):
    return max(1, int(round(v * u)))


def humanoid(m, H, mats, wide=1.0, legs=True, head=8, parent=None, y0=0):
    """기본 사람 체형 (키 H 픽셀). mats: head/body/arm/leg 재질. 돌려주는 g 에 각 부위 좌표."""
    u = H / 32
    lw, lh = ru(4 * wide, u), ru(12, u)
    bw, bh, bd = ru(8 * wide, u), ru(12, u), ru(4 * wide + 1, u)
    hs = ru(head, u)
    aw = ru(4, u)
    yb = y0 + lh
    body = m.bone('body', parent, pivot=(0, yb, 0))
    m.box(body, (-bw / 2, yb, -bd / 2), (bw, bh, bd), mats['body'])
    hd = m.bone('head', body, pivot=(0, yb + bh, 0))
    m.box(hd, (-hs / 2, yb + bh, -hs / 2), (hs, hs, hs), mats['head'])
    for side, s in ((-1, 'r'), (1, 'l')):
        ax = bw / 2 + aw / 2
        arm = m.bone(f'arm_{s}', body, pivot=(side * ax, yb + bh - ru(2, u), 0))
        m.box(arm, (side * ax - aw / 2, yb + bh - ru(12, u), -aw / 2), (aw, ru(12, u), aw), mats['arm'])
        if legs:
            leg = m.bone(f'leg_{s}', parent, pivot=(side * lw / 2, yb, 0))
            m.box(leg, (side * lw / 2 - lw / 2, y0, -lw / 2), (lw, lh, lw), mats['leg'])
    return {'u': u, 'yb': yb, 'bw': bw, 'bh': bh, 'bd': bd, 'hs': hs, 'aw': aw, 'lw': lw, 'top': yb + bh + hs,
            'neck': yb + bh, 'ax': bw / 2 + aw / 2}


class Scaled:
    """작게 설계한 좌표를 k 배로 키워 큐브를 넣음 (픽셀 수를 늘려 텍셀 밀도 유지)."""
    def __init__(self, m, k):
        self.m, self.k = m, k

    def bone(self, name, parent=None, pivot=(0, 0, 0), rot=(0, 0, 0)):
        return self.m.bone(name, parent, tuple(v * self.k for v in pivot), rot)

    def box(self, bone, frm, size, mat):
        return self.m.box(bone, tuple(v * self.k for v in frm), tuple(max(1, round(v * self.k)) for v in size), mat)

    def __getattr__(self, name):
        return getattr(self.m, name)


def fur(c, seed=0, lv=0, stripe=None, period=4):
    """털: 짧은 세로 결 + 배 쪽 어둡게. stripe 색이 있으면 앞뒤(z) 방향 줄무늬."""
    r = R(c)
    s = R(stripe) if stripe else None

    def m(t):
        if s and t.face != 'bottom' and math.floor(t.p[2] / period) % 2 == 0 and math.floor(t.p[2]) % period < period / 2:
            return pick(s, form(t, 0.5, 0.5, 0.3) + tex_jitter(t, seed, 0.2)), False
        x = lv + form(t, 0.7, 0.7, 0.4) + tex_jitter(t, seed, 0.3) + 0.4 * math.sin(t.p[0] * 2.1 + t.p[2] * 1.3 + h3(t.p[0] // 2, t.p[2] // 2, 0, seed) * 3)
        return pick(r, x), False
    return m


def quad(m, mats, bw, bh, bl, lh, lw, head, head_y, head_z, neck=None, leg_in=0.5):
    """네발 짐승. 몸통 앞이 -z. head=(w,h,d), 머리 뒷면이 head_z, 머리 가운데 높이 head_y.
    neck=(w,d) 면 몸통 앞 위에서 머리까지 목 상자. 머리·목은 몸통 앞 위를 축으로 같이 돎."""
    yb = lh
    body = m.bone('body', None, pivot=(0, yb + bh / 2, 0))
    m.box(body, (-bw / 2, yb, -bl / 2), (bw, bh, bl), mats['body'])
    for n, sx, sz in (('fl', 1, -1), ('fr', -1, -1), ('bl', 1, 1), ('br', -1, 1)):
        x, z = sx * (bw / 2 - lw / 2 - leg_in), sz * (bl / 2 - lw / 2 - leg_in)
        leg = m.bone(f'leg_{n}', None, pivot=(x, yb, z))
        m.box(leg, (x - lw / 2, 0, z - lw / 2), (lw, yb + 1, lw), mats['leg'])
    hw, hh, hd = head
    hd_b = m.bone('head', body, pivot=(0, yb + bh - 2, -bl / 2 + 2))
    if neck:
        nw, nd = neck
        y0 = yb + bh - 4
        m.box(hd_b, (-nw / 2, y0, head_z - 1), (nw, head_y - y0 + 1, nd), mats.get('neck', mats['body']))
    m.box(hd_b, (-hw / 2, head_y - hh / 2, head_z - hd), (hw, hh, hd), mats['head'])
    return {'yb': yb, 'top': yb + bh, 'front': -bl / 2, 'back': bl / 2, 'head_front': head_z - hd, 'head_top': head_y + hh / 2}


def saddle(m, bone, top, z0, w, l, leather='#6b3f2a', trim_c='#c9a24a'):
    """등 위 안장 + 앞 손잡이 + 옆 덮개."""
    m.box(bone, (-w / 2, top, z0), (w, 1, l), trim(plain(leather), trim_c))
    m.box(bone, (-w / 2 + 1, top + 1, z0 + l - 1), (w - 2, 2, 1), plain(leather, 0.3))
    m.box(bone, (-1, top + 1, z0), (2, 2, 1), plain(trim_c, 0.4))
