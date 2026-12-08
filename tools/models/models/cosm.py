"""착용 꾸미기 24종 (머리·얼굴·등·허리). 플레이어 몸 기준 좌표: 발 y=0, 몸통 x -4~4·y 12~24·z -2~2, 머리 x -4~4·y 24~32·z -4~4, 앞이 -z.
모자 겉옷 층(머리 +0.5)과 겹치지 않게 머리 꾸미기는 4.5 바깥에 붙임. 파일마다 make('<id>') 로 하나씩 만듦."""
import math

from kit import plain, plate, glow, cloth, bone, wood, fur, rock, seams, trim, R
from paint import pick, form, tex_jitter, h3
from vox import Model

GOLD = '#d8b050'
H = 'head'


def crown_band(m, b, mat, y=31.5, h=2):
    for x, z, w, d in ((-5, -5, 10, 0.5), (-5, 4.5, 10, 0.5), (-5, -4.5, 0.5, 9), (4.5, -4.5, 0.5, 9)):
        m.box(b, (x, y, z), (w, h, d), mat)


def ash_crown(m):
    b = m.bone('crown', pivot=(0, 32, 0))
    obsidian = rock('#30283d', 11, 2.3)
    gold = plate('#b58443', 13, rivet=False)
    for y, inset, rim in ((31.55, 0, gold), (32.55, -.14, obsidian), (33.55, 0, gold)):
        for side in (-1, 1):
            m.cbox(b, 0, y, side * (4.5 - inset), (10, 1, 1), rim)
            m.cbox(b, side * (4.5 - inset), y, 0, (1, 1, 8), rim)
    for side in (-1, 1):
        for front in (-1, 1):
            horn = m.bone(f'ash_horn_{side}_{front}', b, (side * 3.65, 33.3, front * 4.3),
                          (11 * front, 0, -11 * side))
            m.cbox(horn, side * 3.65, 33.3, front * 4.1, (3, 3, 2), obsidian)
            m.cbox(horn, side * 3.85, 35.9, front * 4.15, (2, 2, 2), obsidian)
            m.cbox(horn, side * 4.05, 37.65, front * 4.12, (1, 1, 1), gold)
    for z in (-4.8, 4.8):
        m.cbox(b, 0, 32.2, z, (3, 3, 2), obsidian)
        m.cbox(b, 0, 34.45, z, (2, 2, 2), obsidian)
        m.cbox(b, 0, 36.25, z, (1, 1, 1), gold)
        m.cbox(b, 0, 32.7, z * 1.21, (1, 2, 1), glow('#f1a052', .15))
    for x in (-5, 5):
        m.cbox(b, x, 32.15, 0, (1, 2, 3), obsidian)
        m.cbox(b, x, 33.8, 0, (1, 2, 1), gold)
    sparks = m.bone('ash_fragments', b, pivot=(0, 35, 0))
    for x, y, z, height in ((-3, 38.9, -3.4, 1), (1, 39.4, -4.65, 2), (4, 38.5, 1, 1), (-2, 39.05, 3.8, 1)):
        m.cbox(sparks, x, y, z, (1, height, 1), plain('#f5be6c', .65))


def deepslate_horns(m):
    b = m.bone('helm', pivot=(0, 30, 0))
    m.box(b, (-5, 29.5, -5), (10, 3, 10), rock('#4a4a55', 1, 2.5))
    m.box(b, (-5, 32.5, -4.5), (10, 1, 9), rock('#4a4a55', 2, 2.5, 0.2))
    m.box(b, (-5.5, 28.5, -5.5), (11, 1.5, 1), rock('#3a3a44', 3, 2.0))
    # 왼쪽 긴 뼈 뿔 (말려 올라감)
    for i, (x, y, z, w) in enumerate(((5, 31, -1, 3), (7.5, 32.5, -0.5, 2.5), (9.5, 34.5, 0, 2), (10.5, 37, 0.5, 1.5), (10, 39, 1, 1))):
        m.box(b, (x, y, z), (w, w, w), bone('#d8ccb0', 4 + i))
    # 오른쪽 부러진 뿔
    m.box(b, (-8, 31, -1), (3, 3, 3), bone('#d8ccb0', 9))
    m.box(b, (-9.5, 32, -0.5), (2, 2, 2), bone('#b8ac90', 10))


def sculk_eclipse(m):
    b = m.bone('crown', pivot=(0, 32, 0))
    crown_band(m, b, plain('#1e2a3a'))
    for x in (-4.5, 3.5):
        m.box(b, (x, 33.5, -5), (1, 3, 0.5), plain('#1e2a3a', 0.3))
    m.box(b, (-1, 33, -5.3), (2, 2, 0.5), glow('#2bd9c9'))
    o = m.bone('orbit', b, pivot=(0, 34, 0))
    for i in range(8):
        a = i * math.pi / 4
        m.box(o, (math.cos(a) * 6 - 0.5, 35 + (i % 2) * 0.5, math.sin(a) * 6 - 0.5), (1, 1, 1), glow('#2bd9c9', 0.2) if i % 2 else plain('#1e2a3a'))


def cat_ears(m):
    b = m.bone('ears', pivot=(0, 32, 0))
    for side in (-1, 1):
        x = side * 3 - 1.5
        m.box(b, (x, 32, -1), (3, 1.5, 1.5), fur('#f2d7b6', 1))
        m.box(b, (x + 0.5, 33.5, -1), (2, 1, 1.5), fur('#f2d7b6', 2))
        m.box(b, (x + 1, 34.5, -1), (1, 1, 1.5), fur('#f2d7b6', 3))
        m.box(b, (x + 0.75, 32.5, -1.3), (1.5, 1.5, 0.5), plain('#f0a8b0'))


def flower_crown(m):
    b = m.bone('crown', pivot=(0, 32, 0))
    crown_band(m, b, plain('#5a8a3a', 0, j=0.4), y=31, h=1.5)
    cols = ['#f0d040', '#e8705a', '#f4f0e8', '#f0d040', '#e8705a', '#9ad070']
    spots = [(-4, -5.3), (-1, -5.3), (2, -5.3), (5, -2), (5, 2), (-5.5, 1), (-5.5, -2.5), (0, 5), (3, 5)]
    for i, (x, z) in enumerate(spots):
        w, d = (1.5, 0.6) if abs(z) > 5 else (0.6, 1.5)
        m.box(b, (x - (0 if abs(z) > 5 else 0.3), 31.5, z), (w, 1.5, d), plain(cols[i % len(cols)], 0.4))


def frog_hood(m):
    b = m.bone('hood', pivot=(0, 30, 0))
    g = plain('#8bd450', 0, j=0.3)
    m.box(b, (-5, 32, -5), (10, 1.5, 10), g)
    m.box(b, (-5, 24, -4.5), (0.5, 8, 9.5), g)
    m.box(b, (4.5, 24, -4.5), (0.5, 8, 9.5), g)
    m.box(b, (-5, 24, 4.5), (10, 8, 0.5), g)
    m.box(b, (-5, 31, -5), (10, 1, 0.5), plain('#f0e8c8'))
    for side in (-1, 1):
        x = side * 2.5 - 1.5
        m.box(b, (x, 33.5, -4), (3, 2.5, 3), g)
        m.box(b, (x + 0.5, 34.5, -4.3), (2, 1.5, 0.5), plain('#f8f8f0', 0.5))
        m.box(b, (x + 1, 34.5, -4.5), (1, 1, 0.5), plain('#2a2228'))
    m.box(b, (-1.5, 33.5, 0.5), (3, 0.5, 3), plain('#4a8a3a', 0.2))
    m.box(b, (-0.5, 34, 1.5), (1, 1, 1), plain('#f0a0c0', 0.3))


def sculk_eyepatch(m):
    b = m.bone('patch', pivot=(0, 28, 0))
    m.box(b, (-3.5, 26, -4.7), (3, 3, 0.5), trim(plain('#1e2a3a'), '#2bd9c9'))
    m.box(b, (-2.5, 27, -4.9), (1, 1, 0.5), glow('#2bd9c9', -0.2))
    for x, z, w, d in ((-4.6, -4.6, 9.2, 0.3), (-4.6, 4.3, 9.2, 0.3), (-4.6, -4.6, 0.3, 9.2), (4.3, -4.6, 0.3, 9.2)):
        m.box(b, (x, 28, z), (w, 0.5, d), plain('#1e2a3a', -0.3))
    m.box(b, (-4.9, 26.5, 1), (0.5, 1.5, 0.5), plain('#1e2a3a'))


def wolf_mask(m):
    b = m.bone('mask', pivot=(0, 26, 0))
    m.box(b, (-4.5, 24, -5), (9, 3, 0.5), bone('#e0d6c0', 1))
    m.box(b, (-1.5, 25.5, -6), (3, 2, 1), bone('#e0d6c0', 2))
    m.box(b, (-1, 27, -6.2), (2, 0.5, 0.5), plain('#2a2228'))
    for x in (-2.5, 1.5):
        m.box(b, (x, 23, -5.2), (1, 1.5, 0.5), bone('#f0ece0', 3))
    for i in range(3):
        m.box(b, (2 + i * 0.8, 24.5 + i * 0.5, -5.3), (0.5, 2, 0.5), plain('#b3261e', 0.2))
    m.box(b, (-4, 25.5, -5.3), (2, 0.5, 0.5), plain('#b3261e', 0.2))
    for x in (-4.6, 4.1):
        m.box(b, (x, 26, -4.6), (0.5, 0.5, 9.2), plain('#5a3a2a'))


def ender_eyes(m):
    m.glow_exempt = True
    b = m.bone('eyes', pivot=(0, 28, 0))
    for x in (-3, 1):
        m.box(b, (x, 27, -4.6), (2, 1, 0.5), glow('#b57bff'))
        m.box(b, (x + (1 if x > 0 else 0), 27.5, -4.7), (1, 0.5, 0.5), glow('#f0e8ff'))


def peach_blush(m):
    b = m.bone('blush', pivot=(0, 26, 0))
    for x in (-4, 2):
        m.box(b, (x, 26, -4.6), (2, 1, 0.5), plain('#ffb3a7', 0.3))


def star_monocle(m):
    b = m.bone('monocle', pivot=(0, 28, 0))
    ring = plate('#ffe680', 1, rivet=False)
    for x, y, w, h in ((0.5, 29, 4, 0.5), (0.5, 25.5, 4, 0.5), (0.5, 26, 0.5, 3), (4, 26, 0.5, 3)):
        m.box(b, (x, y, -5), (w, h, 0.5), ring)
    m.box(b, (1, 26, -4.8), (3, 3, 0.3), plain('#e8f4ff', 0.8))
    m.box(b, (4.5, 22, -4.8), (0.5, 4, 0.5), ring)
    m.box(b, (4, 29.5, -5.1), (1, 1, 0.5), glow('#fff4a0'))


def brass_glasses(m):
    b = m.bone('glasses', pivot=(0, 28, 0))
    br = plate('#b08d57', 1, rivet=False)
    for x0 in (-4, 0.5):
        for x, y, w, h in ((x0, 28.5, 3.5, 0.5), (x0, 25.5, 3.5, 0.5), (x0, 26, 0.5, 2.5), (x0 + 3, 26, 0.5, 2.5)):
            m.box(b, (x, y, -5), (w, h, 0.5), br)
        m.box(b, (x0 + 0.5, 26, -4.8), (2.5, 2.5, 0.3), plain('#d8ecf0', 0.6))
    m.box(b, (-0.5, 27.5, -5), (1, 0.5, 0.5), br)
    for x in (-4.6, 4.1):
        m.box(b, (x, 27.5, -4.6), (0.5, 0.5, 6), br)


# ---- 등 날개 (기획서 12-1): 팔 포함 어깨 폭 16px 기준 완전 전개 40px 이상. 완전 전개 모양으로 그리고,
# 게임에서 지상에선 cwing 뿌리를 뒤로 젖히고 cwing_*_tip 바깥 관절을 더 꺾어 약 24px(1.5블록) 반접힘.
WY = 23  # 날개 뿌리 높이 (어깨뼈)
WZ = 3   # 날개 면 (등 뒤)


def side_x(side, x0, w):
    """오른쪽(-x)은 거울: 바깥쪽 끝이 x0+w 인 상자의 시작 x."""
    return x0 if side > 0 else -x0 - w


def shaped(rows, fill, edge, dots=None):
    """날개 면 재질: rows = [(y0, y1, x0, x1)] 로 정한 모양(|x| 기준) 바깥 1칸은 진한 테두리, dots 면 테두리에 흰 점."""
    def inside(x, y):
        return any(y0 <= y < y1 and x0 <= x < x1 for y0, y1, x0, x1 in rows)

    def m(t):
        x, y = abs(t.p[0]), t.p[1]
        if t.face in ('front', 'back'):
            if not inside(x, y):
                return None
            if not (inside(x + 1, y) and inside(x - 1, y) and inside(x, y + 1) and inside(x, y - 1)):
                if dots and (math.floor(x) + math.floor(y)) % 3 == 0:
                    return pick(R(dots), 0.6), False
                return pick(R(edge), form(t, 0.3, 0.3, 0)), False
        return fill(t, x, y)
    return m


def rows_boxes(m, bone, side, rows, mat, z=WZ):
    for y0, y1, x0, x1 in rows:
        m.box(bone, (side_x(side, x0, x1 - x0), y0, z), (x1 - x0, y1 - y0, 1), mat)


def poly_in(pts, x, y):
    """점이 다각형 안인지 (짝홀 규칙)."""
    inside = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def seg_d(px, py, a, b):
    """점과 선분 사이 거리."""
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    u = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / max(1e-6, dx * dx + dy * dy)))
    return math.hypot(px - x1 - u * dx, py - y1 - u * dy)


def plane(inside, fill, edge, dots=None, edge_glow=False, dots_glow=None):
    """판 하나에 모양(inside)·테두리·무늬를 텍셀 단위로 칠함. 모양 밖은 투명 → 상자 하나로 복잡한 실루엣."""
    def m(t):
        x, y = abs(t.p[0]), t.p[1]
        if t.face not in ('front', 'back'):
            return (fill(t, x, y) if inside(x, y) else None)
        if not inside(x, y):
            return None
        if not (inside(x + 1, y) and inside(x - 1, y) and inside(x, y + 1) and inside(x, y - 1)):
            if dots and (math.floor(x) * 3 + math.floor(y)) % 4 == 0:
                return pick(R(dots), 0.7), edge_glow if dots_glow is None else dots_glow
            return pick(R(edge), form(t, 0.2, 0.2, 0)), edge_glow
        return fill(t, x, y)
    return m


def plane_box(m, bone, side, x0, x1, y0, y1, z, mat):
    m.box(bone, (side_x(side, x0, x1 - x0), y0, z), (x1 - x0, y1 - y0, 1), mat)


def lava_wings(m):
    """용암비늘 비룡익: 위로 솟은 날개 끝(머리보다 높이), 손목에서 부채꼴로 퍼지는 뼈 손가락 5개, 손가락 사이 물결 피막,
    손목 뼈 발톱, 용암 균열만 발광하는 검붉은 피막."""
    S = (2, 21)

    def P(x, y):
        # 펼친 양 끝은 어깨 16px 기준 약 2.5~2.6블록으로 잡는다.
        return (S[0] + x * 0.73, S[1] + y * 0.85)
    wrist = P(10.8, 13.4)
    tips = [P(20.5, 24), P(24.6, 15), P(24, 3.6), P(20, -6.7), P(12.2, -11)]
    body = P(0.5, -9)
    # 피막 윤곽: 손가락 끝 사이를 손목 쪽으로 파인 호로 이음 (물결 끝)
    def scallop(a, b, sag, n=6):
        out = []
        for i in range(1, n):
            u = i / n
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            d = math.sin(math.pi * u) * sag
            out.append((x + (wrist[0] - x) * d, y + (wrist[1] - y) * d))
        return out
    outline = [S, wrist]
    chain = tips + [body]
    outline.append(tips[0])
    for a, b, sag in zip(chain, chain[1:], (0.19, 0.31, 0.22, 0.29, 0.20)):
        outline += scallop(a, b, sag) + [b]
    inside = lambda x, y: poly_in(outline, x, y)
    MEM, MEM2, LAVA, HOT = R('#853124'), R('#421b20'), R('#f7732a'), R('#ffd27c')
    arcs = []
    for i, (upper, lower) in enumerate(zip(tips, tips[1:])):
        tx, ty = (upper[0] + lower[0]) / 2, (upper[1] + lower[1]) / 2
        dx, dy = tx - wrist[0], ty - wrist[1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        points = [(wrist[0] + dx * u + nx * turn, wrist[1] + dy * u + ny * turn)
                  for u, turn in ((0.22, 0.2), (0.4, -0.65), (0.52, 0.35), (0.73, -0.25))]
        arcs.extend(zip(points, points[1:]))
        if i in (1, 3):
            arcs.append((points[2], (points[2][0] + dx * 0.09 + nx * 1.4, points[2][1] + dy * 0.09 + ny * 1.4)))

    def fill_front(t, x, y):
        # 뒤에서 보이는 피막에 갈라진 균열과 손가락 주변의 어두운 고랑을 칠한다.
        d = math.hypot(x - wrist[0], y - wrist[1])
        vein = min(seg_d(x, y, a, b) for a, b in arcs)
        if vein < 0.48:
            return pick(HOT if d < 5 else LAVA, 0.75 - 0.03 * d), True
        rib = min(seg_d(x, y, wrist, tp) for tp in tips)
        texture = form(t, 0.21, 0.18, 0.05) + tex_jitter(t, 4, 0.16)
        if vein < 1.25:
            return pick(MEM, 0.56 + texture), False
        return pick(MEM if d < 13 else MEM2, texture + 0.26 - 0.025 * d - (0.27 if rib < 1.5 else 0)), False

    def fill_back(t, x, y):
        d = math.hypot(x - wrist[0], y - wrist[1])
        return pick(MEM2, 0.3 - 0.05 * d + tex_jitter(t, 6, 0.3)), False

    split = wrist[0] - 0.5
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'cwing_{s}', pivot=(side * S[0], S[1], WZ), rot=(0, 0, 0))
        tip = m.bone(f'cwing_{s}_tip', w, pivot=(side * wrist[0], wrist[1], WZ))
        ins_in = lambda x, y: inside(x, y) and x < split
        ins_out = lambda x, y: inside(x, y) and x >= split
        for bone_, ins, x0, x1 in ((w, ins_in, 1, split), (tip, ins_out, split, 21)):
            plane_box(m, bone_, side, x0, x1, 8, 44, WZ + 0.65, plane(ins, fill_back, '#1a1017'))
            plane_box(m, bone_, side, x0, x1, 8, 44, WZ + 2.25, plane(ins, fill_front, '#471a22'))
        # 팔뼈 (어깨→손목) 2칸 굵기, 손가락 뼈 1칸: 피막 앞에 도드라지게
        L = math.hypot(wrist[0] - S[0], wrist[1] - S[1])
        arm = m.bone(f'arm_{s}w', w, pivot=(side * S[0], S[1], WZ), rot=(0, 0, side * math.degrees(math.atan2(wrist[1] - S[1], wrist[0] - S[0]))))
        m.box(arm, (side_x(side, S[0], L), S[1] - 1, WZ + 1.5), (L, 2, 2), bone('#42292d', 1))
        m.box(arm, (side_x(side, S[0] + 1, L - 2), S[1] + 0.3, WZ + 3.05), (L - 2, 1, 1), bone('#72504a', 17))
        for k in (0.35, 0.65):  # 앞날 가시
            m.box(arm, (side_x(side, S[0] + L * k, 1), S[1] + 1, WZ + 2), (1, 2, 1), bone('#b39279', 20 + int(k * 10)))
        m.box(tip, (side_x(side, wrist[0] - 1.5, 3), wrist[1] - 1.4, WZ + 1), (3, 3, 3), bone('#513338', 2))
        m.box(tip, (side_x(side, wrist[0] - 0.8, 1), wrist[1] + 1.6, WZ + 2.35), (1, 3, 1), bone('#d3a88d', 3))
        m.box(tip, (side_x(side, wrist[0] - 1.15, 1), wrist[1] + 4.25, WZ + 2.1), (1, 1, 1), bone('#e0baa0', 23))
        for i, tp in enumerate(tips):
            ln = math.hypot(tp[0] - wrist[0], tp[1] - wrist[1])
            ang = math.degrees(math.atan2(tp[1] - wrist[1], tp[0] - wrist[0]))
            f = m.bone(f'finger_{s}{i}', tip, pivot=(side * wrist[0], wrist[1], WZ), rot=(0, 0, side * ang))
            m.box(f, (side_x(side, wrist[0], ln), wrist[1] - 0.5, WZ + 3.05), (ln, 1, 1), bone('#533237', 4 + i))
            m.box(f, (side_x(side, wrist[0] + 1, ln * 0.5), wrist[1] - 0.45, WZ + 3.5), (ln * 0.5, 1, 0.5), bone('#795048', 30 + i))
            m.box(f, (side_x(side, wrist[0] + ln - 0.35, 1), wrist[1] - 0.5, WZ + 2.9), (1, 1, 1), bone('#cba58c', 10 + i))
        body_l = math.hypot(body[0] - wrist[0], body[1] - wrist[1])
        f = m.bone(f'finger_{s}5', w, pivot=(side * wrist[0], wrist[1], WZ),
                   rot=(0, 0, side * math.degrees(math.atan2(body[1] - wrist[1], body[0] - wrist[0]))))
        m.box(f, (side_x(side, wrist[0], body_l), wrist[1] - 0.5, WZ + 3.05), (body_l, 1, 1), bone('#533237', 9))


def glass_butterfly(m):
    """유리날개 호랑나비: 뾰족하게 위로 솟은 앞날개 + 둥근 뒷날개, 진한 테두리에 흰 점, 날개맥, 크림→핑크·하늘→라벤더 그라데이션,
    뒷날개 눈알 무늬와 앞날개 끝 점만 은은히 빛남. 앞·뒷날개 깊이를 달리해 겹쳐 보임."""
    S = (1.5, 20)
    fore = [(0, 0), (3, 9), (7, 14), (12, 16.5), (17, 16), (20, 13.5), (20.5, 10), (18, 6), (13, 2.5), (6, -0.5)]
    hind = [(0, -0.5), (7, -0.5), (12, -3), (14, -7), (13, -11), (10, -14), (6, -15), (3, -13), (0.5, -8)]
    F = [(S[0] + x, S[1] + y) for x, y in fore]
    Hh = [(S[0] + x, S[1] + y) for x, y in hind]
    CREAM, PINK, SKY, LAV = R('#f6ead2'), R('#ffb6d2'), R('#a8dcf8'), R('#c4b8f4')

    def veins(x, y, base):
        a = math.atan2(y - base[1], x - base[0])
        return abs(math.sin(a * 6)) < 0.12 and math.hypot(x - base[0], y - base[1]) > 3

    def fill_f(t, x, y):
        if veins(x, y, S):
            return pick(R('#4a3450'), 0.2), False
        if (17.5 < x < 19.5 and 11 < y - S[1] < 13):
            return pick(R('#fff6c8'), 0.6), True
        if h3(math.floor(x), math.floor(y), 1, 31) > 0.975:
            return pick(R('#ffffff'), 0.8), True  # 반짝이는 비늘
        d = math.hypot(x - S[0], y - S[1]) / 21
        r = CREAM if d < 0.3 else (PINK if d < 0.7 else R('#d890e8'))
        return pick(r, 0.5 + 0.4 * (d % 0.45) + form(t, 0.1, 0.1, 0) + tex_jitter(t, 3, 0.18)), False

    def fill_h(t, x, y):
        if veins(x, y, (S[0], S[1] - 0.5)):
            return pick(R('#4a3450'), 0.2), False
        cx, cy = S[0] + 8, S[1] - 7
        if math.hypot(x - cx, y - cy) < 1.6:
            return pick(R('#ff8ab8'), 0.6), True
        if h3(math.floor(x), math.floor(y), 2, 37) > 0.975:
            return pick(R('#ffffff'), 0.8), True
        d = math.hypot(x - S[0], y - S[1]) / 15
        return pick(SKY if d < 0.6 else LAV, 0.5 - 0.3 * d + tex_jitter(t, 4, 0.18)), False

    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'cwing_{s}', pivot=(side * S[0], S[1], WZ))
        plane_box(m, w, side, 1, 23, S[1] - 1, S[1] + 18, WZ + 1, plane(lambda x, y: poly_in(F, x, y), fill_f, '#2e2036', '#fbf6ff', dots_glow=True))
        h = m.bone(f'cwing_{s}_tip', w, pivot=(side * S[0], S[1] - 1, WZ))
        plane_box(m, h, side, 1, 17, S[1] - 16, S[1], WZ + 1.6, plane(lambda x, y: poly_in(Hh, x, y), fill_h, '#2e2036', '#fbf6ff', dots_glow=True))
    th = m.bone('thorax', pivot=(0, 18, WZ))
    m.box(th, (-1, 6, WZ - 0.2), (2, 15, 2), plain('#3a2a40', 0.2))
    for side in (-1, 1):
        a = m.bone(f'antenna_{"l" if side > 0 else "r"}', th, pivot=(side * 0.5, 21, WZ), rot=(0, 0, -25 * side))
        m.box(a, (side * 0.5 - 0.5, 21, WZ), (1, 6, 1), plain('#3a2a40'))
        m.box(a, (side * 0.5 - 0.5, 27, WZ), (1, 1, 1), glow('#ffe8f4', 0))


def dawn_wings(m):
    """새벽구름 아기날개: 위로 휘어 오르는 날개뼈, 덮깃 2겹(분홍빛 흰색) + 길게 늘어진 칼깃(하늘빛), 바깥 칼깃은 부채처럼 벌어지고
    칼깃 끝만 새벽빛으로 은은히 발광."""
    WHITE, BLUSH, SKY, DEEP = R('#fbfcff'), R('#ffd0e4'), R('#d8ecff'), R('#dfe6f5')

    def feather(seed, k0, glow_tip=False):
        def mt(t):
            if t.face not in ('front', 'back'):
                return pick(DEEP, 0.2), False
            v = t.fy / max(1, t.fh - 1)
            if glow_tip and t.fy >= t.fh - 2:
                return pick(R('#fff2c0'), 0.9), True
            edge = t.fx in (0, t.fw - 1)
            r = BLUSH if v + k0 < 0.35 else (WHITE if v + k0 < 0.75 else SKY)
            shaft = t.fw >= 3 and t.fx == t.fw // 2
            return pick(r, (-0.9 if edge else 0.45) - 0.25 * v + tex_jitter(t, seed, 0.12)), False
        return mt

    def arm_pt(u):
        return (2 + 9 * u, 21 + 9 * u ** 1.5)
    for side, s in ((-1, 'r'), (1, 'l')):
        w = m.bone(f'cwing_{s}', pivot=(side * 2, 21, WZ))
        tip = m.bone(f'cwing_{s}_tip', w, pivot=(side * arm_pt(0.5)[0], arm_pt(0.5)[1], WZ))
        n = 14
        for i in range(n):
            u = i / (n - 1)
            x, y = arm_pt(u)
            par = w if u < 0.5 else tip
            # 칼깃: 안쪽은 아래로 늘어지고 바깥으로 갈수록 길어지며 부채처럼 돌아 끝은 머리 위로 솟음
            ln = round(9 + 8 * u)
            ang = 8 + 130 * u ** 1.4
            f = m.bone(f'prim_{s}{i}', par, pivot=(side * x, y, WZ), rot=(0, 0, side * ang))
            m.box(f, (side * x - 1.5, y - ln, WZ + 0.4 * (i % 2)), (3, ln, 1), feather(20 + i, 0.15, glow_tip=u > 0.4))
            # 덮깃 2겹 (등 뒤쪽 = +z 에 얹힘)
            c2 = m.bone(f'cov2_{s}{i}', par, pivot=(side * x, y, WZ), rot=(0, 0, side * ang * 0.9))
            m.box(c2, (side * x - 1.5, y - round(ln * 0.6), WZ + 1.2), (3, round(ln * 0.6), 1), feather(40 + i, -0.2))
            c1 = m.bone(f'cov1_{s}{i}', par, pivot=(side * x, y, WZ), rot=(0, 0, side * ang * 0.8))
            m.box(c1, (side * x - 1.5, y - round(ln * 0.35), WZ + 2), (3, round(ln * 0.35), 1), feather(60 + i, -0.4))
        # 날개뼈 (위로 휘어 오름)
        for i in range(7):
            u0, u1 = i / 7, (i + 1) / 7
            (x0, y0), (x1, y1) = arm_pt(u0), arm_pt(u1)
            par = w if u0 < 0.5 else tip
            seg = m.bone(f'bone_{s}{i}', par, pivot=(side * x0, y0, WZ), rot=(0, 0, side * math.degrees(math.atan2(y1 - y0, x1 - x0))))
            m.box(seg, (side_x(side, x0, math.hypot(x1 - x0, y1 - y0) + 0.6), y0 - 1, WZ + 1), (math.hypot(x1 - x0, y1 - y0) + 0.6, 2, 2.4), feather(80 + i, -0.5))


def twin_blades(m):
    b = m.bone('blades', pivot=(0, 18, 2.5))
    for side in (-1, 1):
        s = m.bone(f'blade_{"l" if side > 0 else "r"}', b, pivot=(0, 18, 2.5), rot=(0, 0, 35 * side))
        m.box(s, (-0.5, 9, 2.6), (1, 16, 0.5), plate('#9aa0aa', 1 + side, rivet=False))
        m.box(s, (-0.25, 9, 2.4), (0.5, 15, 0.3), plain('#d8dce4', 0.6))
        m.box(s, (-2, 25, 2.5), (4, 1, 1), plate('#2b2b33', 3, rivet=False))
        m.box(s, (-0.5, 26, 2.5), (1, 3, 1), plain('#3a2a20'))
    m.box(b, (-4.5, 17, 2.1), (9, 1, 0.5), plain('#3a2a20'))


def storm_cloth(color, seed, edge, tails):
    textile = cloth(color, seed)

    def material(t):
        x, y, _ = t.p
        hem = tails[min(len(tails) - 1, int(abs(x)))]
        if y < hem:
            return None
        if t.face in ('front', 'back'):
            if y <= hem + .9 or (abs(x) >= 4.7 and y < 18):
                return edge, False
            if t.face == 'back' and 7 <= y <= 15 and abs(x) < 3.8:
                # 두 갈래 갈고리와 계단식 띠를 후면 천에 직접 수놓음.
                for sx in (-1, 1):
                    u = abs(x - 1.8 * sx)
                    v = abs(y - 10.5 - sx)
                    if .8 < u + .95 * v < 1.85 or (u < .5 and 2 <= v < 3.3):
                        return (118, 157, 190), False
        return textile(t)

    return material


def storm_cape(m):
    c = m.bone('cape', pivot=(0, 24, 2.2))
    under = storm_cloth('#24274c', 24, (126, 102, 130), (4, 5, 3, 5, 7, 10))
    outer = storm_cloth('#354377', 25, (194, 154, 123), (7, 7, 8, 6, 9, 11))
    m.box(c, (-5.5, 3, 2.8), (11, 20, 1), under)
    m.box(c, (-5.5, 6, 3.95), (11, 16, 1), outer)
    for i, (x, y, z, h, tilt) in enumerate(((-3.7, 8.5, 4.3, 13, -9), (-1.5, 8.2, 4.1, 14, -4),
                                        (1.2, 8.5, 4.02, 14, 4), (3.8, 9.5, 4.35, 12, 8))):
        fold = m.bone(f'mantle_fold_{i}', c, (x, y + h, z), (-5, 0, tilt))
        m.cbox(fold, x, y, z, (2, h, 1), cloth('#425381', 26, lv=-.05))

    collar = m.bone('mantle_collar', pivot=(0, 23, 2.8), rot=(-9, 0, 0))
    m.box(collar, (-5.5, 21, 3.65), (11, 3, 2), trim(cloth('#333961', 27), '#bb8d6e', top=False))
    m.box(collar, (-4.5, 23.5, -.8), (9, 1, 6), cloth('#3e4975', 28))
    m.box(collar, (1.5, 22.8, -3), (3, 1, 3), cloth('#3e4975', 29))
    m.cbox(collar, 3, 21.8, -2.9, (3, 3, 1), plate('#aa7353', 30, rivet=False))
    m.cbox(collar, 3, 22.45, -3.42, (2, 2, 1), plate('#e1ac67', 31, rivet=False))
    m.cbox(collar, 3, 22.95, -3.88, (1, 1, 1), plain('#ffdb9e', .2))
    m.cbox(collar, 3.5, 20.2, -2.93, (1, 2, 1), plain('#bd9063'))


def bear_backpack(m):
    b = m.bone('pack', pivot=(0, 18, 2))
    m.box(b, (-3.5, 13, 2), (7, 9, 4), fur('#c8873a', 1))
    m.box(b, (-2, 14, 6), (4, 3, 1), fur('#e8c890', 2))
    m.box(b, (-0.5, 16.5, 6.5), (1, 0.5, 0.5), plain('#2a1e1a'))
    m.box(b, (-2.5, 18, 6), (1, 1, 0.3), plain('#2a1e1a'))
    m.box(b, (1.5, 18, 6), (1, 1, 0.3), plain('#2a1e1a'))
    for x in (-3.5, 1.5):
        m.box(b, (x, 22, 3), (2, 2, 2), fur('#c8873a', 3))
    for x in (-3, 2):
        m.box(b, (x, 12, -2.3), (1, 12, 0.3), plain('#5a3a2a'))
        m.box(b, (x, 23.5, -2.3), (1, 0.5, 4.5), plain('#5a3a2a'))


def belt(m, b, c='#6b4a2f', y=12):
    for x, z, w, d in ((-4.5, -2.5, 9, 0.5), (-4.5, 2, 9, 0.5), (-4.5, -2, 0.5, 4), (4, -2, 0.5, 4)):
        m.box(b, (x, y, z), (w, 1.5, d), plain(c))
    m.box(b, (-1, y - 0.25, -2.75), (2, 2, 0.5), plate('#c8a050', 1, rivet=False))


def rusty_chains(m):
    b = m.bone('chains', pivot=(0, 12, 0))
    rust = plate('#8a5a3a', 2, rivet=False)
    for i in range(9):
        x = -4.5 + i
        m.box(b, (x, 12 - (0.5 if i % 2 else 0), -2.7), (1, 1, 0.5), rust)
        m.box(b, (x, 12 - (0.5 if i % 2 == 0 else 0), 2.2), (1, 1, 0.5), rust)
    for i in range(4):
        m.box(b, (4.3, 11 - i * 1.2, -0.5 + (i % 2) * 0.5), (0.5, 1, 1), rust)


def soul_lantern(m):
    b = m.bone('belt', pivot=(0, 12, 0))
    belt(m, b)
    lan = m.bone('lantern', b, pivot=(4.5, 12, 0))
    m.box(lan, (4.5, 10, -0.25), (0.5, 2, 0.5), plain('#3a3a40'))
    m.box(lan, (3.75, 6.5, -1), (2, 3.5, 2), plate('#3a3a40', 3, rivet=False))
    m.box(lan, (4, 7, -1.2), (1.5, 2.5, 2.4), glow('#6fe3e0'))


def quiver_belt(m):
    b = m.bone('belt', pivot=(0, 12, 0))
    belt(m, b, '#8b5a2b')
    q = m.bone('quiver', b, pivot=(0, 18, 2.5), rot=(0, 0, 25))
    m.box(q, (-1.5, 11, 2.5), (3, 11, 3), trim(plain('#8b5a2b'), '#c8a050'))
    for x, z in ((-1, 3), (0, 4), (0.5, 3)):
        m.box(q, (x, 22, z), (0.5, 3, 0.5), wood('#d8c8a0', 4))
        m.box(q, (x - 0.25, 25, z - 0.25), (1, 1.5, 1), plain('#f0f0f0'))


def tail(m, cols, segs, turns):
    prev, z, y = None, 2, 12.5
    for i, ((w, ln), (pitch, yaw), color) in enumerate(zip(segs, turns, cols, strict=True)):
        prev = m.bone(f'tail{i}', prev, pivot=(0, y, z), rot=(pitch, yaw, 0))
        m.box(prev, (-w / 2, y - w / 2, z), (w, w, ln), fur(color, 1 + i))
        z += ln


def fox_tail(m):
    # 허리에서 대각선으로 내려오며 풍성해지고, 넓은 크림색 끝이 뒤에서도 남는다.
    tail(m, ['#d76631', '#eb7734', '#ff9a50', '#f4ecdc', '#e9dcc9'],
         [(2, 2), (3, 3), (4, 3), (3, 2), (2, 1)],
         [(16, 30), (9, 14), (10, -3), (7, -9), (3, -7)])


def cat_tail(m):
    # 여우와 반대쪽에서 늘어졌다가 꼬리 끝만 위로 둥글게 말린다.
    tail(m, ['#211f27', '#28242f', '#2f2838', '#3a2f42', '#3e3346'],
         [(2, 2), (2, 3), (1, 3), (1, 2), (1, 2)],
         [(27, -32), (14, -13), (-26, -5), (-37, 4), (-35, 15)])


def pixel_balloon(m):
    b = m.bone('balloon', pivot=(0, 12, 2.5))
    m.box(b, (-0.25, 12, 2.5), (0.5, 24, 0.5), plain('#f0f0f0', 0.4))
    hb = m.bone('lantern', b, pivot=(0, 36, 3))
    pink = plain('#ff6b9a', 0.2)
    for x, y, w, h in ((-3, 38, 2, 3), (1, 38, 2, 3), (-2.5, 36, 5, 2), (-1.5, 35, 3, 1), (-0.5, 34, 1, 1), (-3.5, 38, 7, 2)):
        m.box(hb, (x, y, 2), (w, h, 2), pink)
    m.box(hb, (-2.5, 40, 1.8), (1, 1, 0.5), plain('#ffd8e8', 0.8))


TABS = {'lava_wings': 'back', 'twin_blades': 'back', 'storm_cape': 'back', 'glass_butterfly': 'back', 'dawn_wings': 'back',
        'bear_backpack': 'back', 'ash_crown': H, 'deepslate_horns': H, 'sculk_eclipse': H, 'cat_ears': H, 'flower_crown': H, 'frog_hood': H,
        'sculk_eyepatch': H, 'wolf_mask': H, 'ender_eyes': H, 'peach_blush': H, 'star_monocle': H, 'brass_glasses': H}


def make(name):
    m = Model(name, 'cosmetics', seed=sum(map(ord, name)) % 97, attach=TABS.get(name, 'body'))
    box = m.box
    # 텍스처 칸은 정수: 얇은 판(0.5)은 1칸으로
    m.box = lambda b, frm, size, mat, tag=None: box(b, frm, tuple(max(1, round(v)) for v in size), mat, tag)
    globals()[name](m)
    return m
