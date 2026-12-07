"""도감류: 스킬 트리, 매일 의뢰 게시판, 보스 도감, 던전 입구."""
from gui_lib import *
from gui_shop import GOLD_ICON, DULL

LANES = {
    'warrior': R('2b0508', '5c0b12', '8f1420', 'c42330', 'e8504a', 'ff8f7a'),
    'hunter': R('06200c', '0d3d17', '17642a', '22913d', '3fc25a', '8ef59a'),
    'miner': R('03201f', '063b3a', '0b6464', '139797', '2dd0c6', '8ef5e6'),
    'explorer': R('3a2604', '6e4a08', 'a8760e', 'dca318', 'f8cc3a', 'fff09a'),
}
SKILL = {
    'region': [0, 0, 400, 246],
    'left_page': [14, 12, 184, 222], 'right_page': [202, 12, 184, 222],
    'lane_centers_x': {'warrior': 60, 'hunter': 152, 'miner': 248, 'explorer': 340},
    'lane_header_y': 22,
    'extras': {
        'node_locked': [404, 0, 22, 22], 'node_available': [426, 0, 22, 22], 'node_learned': [448, 0, 22, 22],
        'node_ultimate': [470, 0, 26, 26],
        'lane_emblems': {'origin': [404, 28], 'size': 16, 'order': ['warrior', 'hunter', 'miner', 'explorer']},
        'link_h_off': [404, 46, 4, 3], 'link_h_on': [408, 46, 4, 3], 'link_v_off': [412, 46, 3, 4], 'link_v_on': [416, 46, 3, 4],
        'skill_point_gem': [420, 46, 9, 9],
        'bookmarks': {'origin': [404, 58], 'size': [12, 40], 'order': ['warrior', 'hunter', 'miner', 'explorer']},
    },
}


def book(c, x, y, w, h, cover, pages_y=10, seed=60):
    m = m_rect(c.w, c.h, (x + 1, y, x + w - 2, y + h - 1)) | m_rect(c.w, c.h, (x, y + 1, x + w - 1, y + h - 2))
    shade(c, m, cover, bevel=2, grad=0.7, base=0.45)
    outline(c, m, cover[0])
    # 가죽 박음질
    for xx in range(x + 4, x + w - 4, 3):
        c.px(xx, y + 3, cover[-1]); c.px(xx, y + h - 4, cover[-2])
    for yy in range(y + 4, y + h - 4, 3):
        c.px(x + 3, yy, cover[-1]); c.px(x + w - 4, yy, cover[-2])
    # 모서리 금속
    for fx in (False, True):
        for fy in (False, True):
            corner_cap(c, x + (w - 12 if fx else 0) - (0 if fx else 0), y + (h - 12 if fy else 0), fx, fy, size=12)
    # 페이지 (책 두께 층)
    half = (w - 24) // 2
    lx, rx = x + 12, x + 12 + half + 4
    py, ph = y + pages_y, h - pages_y * 2
    for k in (3, 2, 1):
        c.rect(lx - k, py + k, half, ph, PARCH[2 + (k % 2)])
        c.rect(rx + k, py + k, half, ph, PARCH[2 + (k % 2)])
    parchment(c, lx, py, half, ph, PARCH, seed=seed, edge=2)
    parchment(c, rx, py, half, ph, PARCH, seed=seed + 1, edge=2)
    # 가운데 접힘 그늘
    for k, col in enumerate([PARCH[1], PARCH[2], PARCH[3]]):
        c.vline(lx + half - 1 - k, py, py + ph - 1, col)
        c.vline(rx + k, py, py + ph - 1, col)
    c.rect(lx + half, py - 1, rx - lx - half, ph + 2, cover[1])
    c.vline(lx + half + 1, py, py + ph - 1, cover[0])
    c.vline(rx - 2, py, py + ph - 1, cover[0])
    return (lx, py, half, ph), (rx, py, half, ph)


def flourish(c, cx, y, col, col2):
    """페이지 장식 꽃무늬 선."""
    for k in range(1, 34):
        c.px(cx - 6 - k, y, col if k % 4 else col2)
        c.px(cx + 6 + k, y, col if k % 4 else col2)
    c.pts([(cx, y - 2), (cx - 1, y - 1), (cx + 1, y - 1), (cx - 2, y), (cx + 2, y), (cx - 1, y + 1), (cx + 1, y + 1), (cx, y + 2)], col2)
    c.px(cx, y, col)
    c.pts([(cx - 4, y), (cx + 4, y)], col2)


def node(state, s=22):
    c = Cv(s, s)
    m = m_poly(s, s, [(s / 2, 0), (s - 1, s / 2), (s / 2, s - 1), (0, s / 2)]) if state != 'ultimate' else m_rect(s, s, (1, 1, s - 2, s - 2))
    if state == 'locked':
        shade(c, m, R('1a1a1e', '2c2c32', '44444c', '5c5c66', '74747e'), bevel=1.5, grad=1, base=0.45)
    elif state == 'available':
        shade(c, m, IRONG[1:], bevel=1.5, grad=1, base=0.55)
    elif state == 'learned':
        shade(c, m, BRASS[1:], bevel=1.5, grad=1, base=0.6)
    else:
        shade(c, m, AMETHG[1:], bevel=2, grad=1, base=0.55)
        for x, y in [(1, 1), (s - 3, 1), (1, s - 3), (s - 3, s - 3)]:
            c.rect(x, y, 2, 2, BRASS[5])
    inner = erode(m, 3)
    c.fill(inner, (20, 14, 12, 255) if state != 'learned' else (48, 26, 10, 255))
    c.fill(edge_in(inner) & ~shift(inner, 1, 1), (0, 0, 0, 255))
    outline(c, m, (8, 6, 6, 255))
    if state == 'available':
        glow(c, m, TEALG[4], radius=0)
        c.fill(edge_in(m) & ~shift(m, -1, -1), TEALG[5])
    return c


def lane_emblem(kind):
    c = Cv(16, 16)
    r = LANES[kind]
    if kind == 'warrior':  # 방패 + 검
        m = m_poly(16, 16, [(2, 2), (13, 2), (13, 8), (7.5, 14), (2, 8)])
        shade(c, m, r, bevel=1, grad=1, base=0.55)
        c.vline(7, 3, 11, IRONG[6]); c.vline(8, 3, 11, IRONG[4]); c.hline(5, 10, 6, BRASS[5])
    elif kind == 'hunter':  # 활
        m = (m_circle(16, 16, 3, 8, 11) & ~m_circle(16, 16, 3, 8, 9.5)) & m_rect(16, 16, (5, 0, 15, 15))
        shade(c, m, WALNUT[2:] + [BRASS[5]], bevel=0, grad=1, base=0.6)
        c.vline(9, 1, 14, (230, 230, 230, 255))
        c.fill(m_line(16, 16, [(3, 8), (14, 8)], 1), IRONG[5]); c.pts([(13, 7), (13, 9), (2, 7), (2, 9)], r[4])
    elif kind == 'miner':  # 곡괭이
        m = m_line(16, 16, [(3, 14), (11, 4)], 2)
        shade(c, m, WALNUT[2:], bevel=0, grad=1, base=0.6)
        head = m_poly(16, 16, [(3, 4), (8, 1), (14, 2), (15, 7), (12, 4), (8, 3)])
        shade(c, head, r, bevel=1, grad=1, base=0.6)
    else:  # 나침반
        m = m_circle(16, 16, 7.5, 7.5, 7)
        shade(c, m, BRASS[1:], bevel=1, grad=1, base=0.55)
        c.fill(m_circle(16, 16, 7.5, 7.5, 5), PARCH[5])
        c.fill(m_poly(16, 16, [(7.5, 2), (9.5, 7.5), (7.5, 8), (5.5, 7.5)]), REDG[3])
        c.fill(m_poly(16, 16, [(7.5, 13), (9.5, 7.5), (5.5, 7.5)]), IRONG[3])
    outline(c, c.mask(), (12, 8, 6, 255), only_outside_canvas_empty=True)
    return c


def bookmark(ramp):
    c = Cv(12, 40)
    m = m_poly(12, 40, [(0, 0), (11, 0), (11, 39), (6, 34), (0, 39)])
    shade(c, m, ramp, bevel=1, grad=0.6, base=0.5)
    c.vline(2, 0, 34, ramp[-1])
    c.vline(9, 0, 34, ramp[1])
    return c


def skill_tree_codex():
    c = Cv(512, 256)
    lp, rp = book(c, 0, 0, 400, 246, LEATHER, seed=61)
    for kind, cx in SKILL['lane_centers_x'].items():
        r = LANES[kind]
        # 계열 세로 띠 (아주 옅게)
        for y in range(48, 226):
            for x in range(cx - 30, cx + 31):
                if (x + y) % 4 == 0 and c.a[y, x, 3]:
                    c.blend(x, y, (*r[3][:3], 34))
        # 머리 원형 문장 자리
        hm = m_circle(512, 256, cx, 30, 11)
        shade(c, hm, r, bevel=1.5, grad=1, base=0.5)
        c.fill(m_circle(512, 256, cx, 30, 8.5), (24, 14, 10, 255))
        outline(c, hm, (12, 6, 4, 255))
        c.paste(lane_emblem(kind), cx - 8, 22)
        flourish(c, cx, 46, PARCH[2], r[3])
    # 페이지 아래 스킬 포인트 자리
    for (x, y, w, h) in (lp, rp):
        c.hline(x + 10, x + w - 10, y + h - 14, PARCH[2])
    e = SKILL['extras']
    for key, st in [('node_locked', 'locked'), ('node_available', 'available'), ('node_learned', 'learned'), ('node_ultimate', 'ultimate')]:
        x, y, w, h = e[key]
        c.paste(node(st, w), x, y)
    ox, oy = e['lane_emblems']['origin']
    for i, k in enumerate(e['lane_emblems']['order']):
        c.paste(lane_emblem(k), ox + i * 16, oy)
    for key, on, horiz in [('link_h_off', False, True), ('link_h_on', True, True), ('link_v_off', False, False), ('link_v_on', True, False)]:
        x, y, w, h = e[key]
        cols = [BRASS[2], BRASS[5], BRASS[2]] if on else [PARCH[1], PARCH[2], PARCH[1]]
        for i, col in enumerate(cols):
            if horiz:
                c.hline(x, x + w - 1, y + i, col)
            else:
                c.vline(x + i, y, y + h - 1, col)
    x, y, _, _ = e['skill_point_gem']
    g = m_poly(512, 256, [(x + 4, y), (x + 8, y + 4), (x + 4, y + 8), (x, y + 4)])
    shade(c, g, TEALG[1:], bevel=1, grad=1, base=0.6)
    outline(c, g, TEALG[0])
    ox, oy = e['bookmarks']['origin']
    for i, k in enumerate(e['bookmarks']['order']):
        c.paste(bookmark(LANES[k]), ox + i * 12, oy)
    return c


# =====================================================================
QUEST = {
    'size': [320, 200],
    'header_plate': [100, 4, 120, 20],
    'notes': [[20, 40, 86, 128], [117, 40, 86, 128], [214, 40, 86, 128]],
    'note_title': [8, 14, 70, 10], 'note_body': [8, 30, 70, 56], 'note_progress': [8, 92, 70, 8], 'note_reward': [8, 106, 70, 14],
    'reroll_box': [12, 176, 90, 16],
}


def daily_quest_board():
    W, H = 320, 200
    c = Cv(W, H)
    # 바깥 나무 틀
    planks(c, 0, 12, W, H - 12, OAK, plank=8, seed=71)
    border(c, 0, 12, W, H - 12, OAK[0])
    bevel_box(c, 1, 13, W - 2, H - 14, OAK[5], OAK[1])
    # 코르크판
    cx0, cy0, cw, ch = 10, 30, W - 20, 142
    r = rng(72)
    for y in range(cy0, cy0 + ch):
        for x in range(cx0, cx0 + cw):
            v = 2 + (1 if r.random() < 0.35 else 0) - (1 if r.random() < 0.15 else 0)
            c.px(x, y, CORK[v])
    inset(c, cx0, cy0, cw, ch, (0, 0, 0, 0), OAK[0], OAK[5])
    c.a[cy0 + 1:cy0 + ch - 1, cx0 + 1:cx0 + cw - 1] = c.a[cy0 + 1:cy0 + ch - 1, cx0 + 1:cx0 + cw - 1]
    for y in range(cy0 + 1, cy0 + ch - 1):
        for x in range(cx0 + 1, cx0 + cw - 1):
            if c.a[y, x, 3] == 0:
                c.px(x, y, CORK[2])
    # 쪽지 3장
    for i, (nx, ny, nw, nh) in enumerate(QUEST['notes']):
        # 그림자
        for y in range(ny + 3, ny + nh + 3):
            for x in range(nx + 3, nx + nw + 3):
                c.blend(x, y, (20, 10, 4, 110))
        parchment(c, nx, ny, nw, nh, PARCH, seed=73 + i, edge=2)
        # 아래 찢긴 끝
        for x in range(nx, nx + nw):
            if (x * 7 + i) % 5 < 2:
                c.px(x, ny + nh - 1, (0, 0, 0, 0))
                c.blend(x, ny + nh - 1, (*CORK[2][:3], 255))
        # 제목 밑줄, 진행 바 홈, 보상 칸
        c.hline(nx + 8, nx + nw - 9, ny + 26, PARCH[2])
        for k in range(4):
            for x in range(nx + 8, nx + nw - 8, 2):
                c.px(x, ny + 38 + k * 13, PARCH[3])
        inset(c, nx + 8, ny + 92, 70, 8, PARCH[2], PARCH[1], PARCH[5])
        rb = m_rect(W, H, (nx + 6, ny + 106, nx + nw - 7, ny + 119))
        shade(c, rb, R('3a1d12', '5c301b', '7e4626', 'a46536'), bevel=0.5, grad=0.6, base=0.5)
        c.hline(nx + 6, nx + nw - 7, ny + 106, BRASS[4])
        # 압정
        pin = m_circle(W, H, nx + nw // 2, ny + 4, 3)
        shade(c, pin, [REDG, LANES['miner'], LANES['explorer']][i][1:], bevel=0, grad=1, base=0.6)
        c.px(nx + nw // 2 - 1, ny + 3, (255, 240, 230, 255))
        outline(c, pin, (20, 6, 4, 255))
    # 위 간판(지붕 모양)
    hx_, hy_, hw, hh = QUEST['header_plate']
    roof = m_poly(W, H, [(hx_ - 14, hy_ + hh + 6), (hx_ + 6, hy_ - 4), (hx_ + hw - 6, hy_ - 4), (hx_ + hw + 14, hy_ + hh + 6)])
    shade(c, roof, WALNUT, bevel=1.5, grad=1, base=0.5)
    outline(c, roof, WALNUT[0])
    plate = m_rect(W, H, (hx_, hy_, hx_ + hw - 1, hy_ + hh - 1))
    shade(c, plate, OAK[2:], bevel=1.5, grad=1, base=0.55)
    inset(c, hx_ + 5, hy_ + 4, hw - 10, hh - 8, (0x3a, 0x1d, 0x10, 255), OAK[0], OAK[5])
    for x, y in [(hx_ + 2, hy_ + 2), (hx_ + hw - 4, hy_ + 2), (hx_ + 2, hy_ + hh - 4), (hx_ + hw - 4, hy_ + hh - 4)]:
        rivet(c, x, y)
    # 아래 선반 + 다시 뽑기 칸
    x, y, w, h = QUEST['reroll_box']
    inset(c, x, y, w, h, (0x24, 0x12, 0x09, 255), OAK[0], OAK[5])
    c.paste(coin_small(), x + 4, y + 4)
    corner_cap(c, 0, 12); corner_cap(c, W - 9, 12, True); corner_cap(c, 0, H - 9, False, True); corner_cap(c, W - 9, H - 9, True, True)
    return c


def coin_small():
    c = Cv(8, 8)
    m = m_ell(8, 8, (0, 0, 7, 7))
    shade(c, m, GOLD_ICON, bevel=1, grad=1, base=0.6)
    c.vline(4, 2, 5, GOLD_ICON[1])
    return c


# =====================================================================
BESTIARY = {
    'size': [360, 220],
    'portrait': [44, 26, 104, 104], 'name_plate': [34, 140, 124, 18], 'subtitle': [34, 162, 124, 10],
    'right_lines': {'origin': [204, 30], 'step': 14, 'count': 8, 'width': 132},
    'reward_box': [202, 152, 136, 40],
    'page_turn_left': [18, 196], 'page_turn_right': [330, 196],
}
TOME = R('0a0610', '160d1f', '24152f', '331f42', '442a57', '57376e')


def boss_bestiary_tome():
    W, H = 360, 220
    c = Cv(W, H)
    lp, rp = book(c, 0, 0, W, H, TOME, pages_y=10, seed=81)
    # 초상화 액자 (금 + 자수정)
    x, y, w, h = BESTIARY['portrait']
    fr = m_rect(W, H, (x - 6, y - 6, x + w + 5, y + h + 5)) & ~m_rect(W, H, (x, y, x + w - 1, y + h - 1))
    shade(c, fr, BRASS[1:], bevel=2, grad=1, base=0.55)
    c.fill(edge_in(fr) & ~shift(fr, 1, 1) & ~shift(fr, -1, -1), BRASS[1])
    for gx, gy in [(x - 5, y - 5), (x + w, y - 5), (x - 5, y + h), (x + w, y + h)]:
        g = m_rect(W, H, (gx, gy, gx + 4, gy + 4))
        shade(c, g, AMETHG[2:], bevel=0, grad=1, base=0.6)
        c.px(gx + 1, gy + 1, (255, 240, 255, 255))
    # 꼭대기 장식
    top = m_poly(W, H, [(x + w // 2 - 12, y - 6), (x + w // 2, y - 16), (x + w // 2 + 12, y - 6)])
    shade(c, top, BRASS[1:], bevel=1, grad=1, base=0.55)
    c.fill(m_circle(W, H, x + w // 2, y - 9, 2.2), REDG[4])
    # 초상화 안: 어두운 안개 배경
    yy, xx = np.mgrid[0:H, 0:W]
    inner = m_rect(W, H, (x, y, x + w - 1, y + h - 1))
    shade(c, inner, R('06040a', '0c0814', '140d1f', '1e142d', '2a1c3d'), bevel=0, grad=-0.3, base=0.4, dome=1.2)
    outline(c, fr | top, (14, 6, 2, 255), only_outside_canvas_empty=False) if False else None
    # 이름판
    x, y, w, h = BESTIARY['name_plate']
    pl = m_poly(W, H, [(x, y + h // 2), (x + 8, y), (x + w - 8, y), (x + w, y + h // 2), (x + w - 8, y + h - 1), (x + 8, y + h - 1)])
    shade(c, pl, TOME[1:], bevel=1, grad=1, base=0.5)
    outline(c, pl, BRASS[3])
    x, y, w, h = BESTIARY['subtitle']
    c.hline(x + 10, x + w - 10, y + h, PARCH[2])
    # 오른쪽 줄
    o = BESTIARY['right_lines']
    for k in range(o['count']):
        yy_ = o['origin'][1] + k * o['step']
        c.px(o['origin'][0], yy_ - 3, TOME[4])
        c.px(o['origin'][0] + 1, yy_ - 3, TOME[3])
        for xx_ in range(o['origin'][0] + 6, o['origin'][0] + o['width'], 2):
            c.px(xx_, yy_, PARCH[3])
    flourish(c, 270, 20, PARCH[2], TOME[4])
    # 보상 상자
    x, y, w, h = BESTIARY['reward_box']
    inset(c, x, y, w, h, PARCH[3], PARCH[1], PARCH[5])
    border(c, x - 1, y - 1, w + 2, h + 2, BRASS[3])
    for gx, gy in [(x - 2, y - 2), (x + w - 1, y - 2), (x - 2, y + h - 1), (x + w - 1, y + h - 1)]:
        c.rect(gx, gy, 3, 3, BRASS[5])
    # 책장 넘김 모서리
    for (px_, py_), flip in [(BESTIARY['page_turn_left'], True), (BESTIARY['page_turn_right'], False)]:
        tri = m_poly(W, H, [(px_, py_ + 12), (px_ + (12 if not flip else -12) * 0, py_), (px_ + (12 if not flip else -12), py_ + 12)]) if True else None
        tri = m_poly(W, H, [(px_ + 12, py_ + 12), (px_ + 12, py_), (px_, py_ + 12)]) if not flip else m_poly(W, H, [(px_, py_ + 12), (px_, py_), (px_ + 12, py_ + 12)])
        shade(c, tri, PARCH[1:5], bevel=0, grad=1, base=0.45)
    return c


# =====================================================================
GATE = {'size': [220, 220], 'portal': [60, 52, 100, 124], 'plaque': [60, 190, 100, 20], 'difficulty_pips': {'origin': [86, 180], 'step': 10, 'count': 5}}


def dungeon_gate_entry():
    W, H = 220, 220
    c = Cv(W, H)
    # 아치 몸체 (심층암 벽돌)
    outer = m_rect(W, H, (20, 60, 199, 205)) | m_ell(W, H, (20, 0, 199, 130))
    inner = m_rect(W, H, (60, 92, 159, 205)) | m_ell(W, H, (60, 40, 159, 150))
    tmp = Cv(W, H)
    bricks(tmp, 0, 0, W, H, DSL, bw=14, bh=8, seed=91)
    c.a[outer & ~inner] = tmp.a[outer & ~inner]
    # 아치 안쪽 띠 돌(홍예석)
    ring = dilate(inner, 4) & ~inner & outer
    shade(c, ring, STONEG[:6], bevel=1, grad=1, base=0.45)
    yy, xx = np.mgrid[0:H, 0:W]
    ang = np.degrees(np.arctan2(yy - 95, xx - 109.5))
    seams = ring & (np.abs((ang + 180) % 15 - 7.5) < 0.6) & (yy < 95)
    c.fill(seams, STONEG[0])
    outline(c, outer, (2, 2, 4, 255))
    # 이끼 덩굴
    for vx, vlen in [(26, 40), (48, 22), (176, 30), (192, 48)]:
        top_y = int(np.nonzero(outer[:, vx])[0][0]) + 2
        for k in range(vlen):
            c.px(vx + int(2 * np.sin(k / 4)), top_y + k, MOSSG[3 + (k % 3 == 0)])
            if k % 5 == 0:
                c.px(vx + int(2 * np.sin(k / 4)) + 1, top_y + k, MOSSG[5])
    # 포털 (보라 소용돌이)
    portal = inner & (yy < 186)
    r_ = np.hypot(xx - 109.5, (yy - 120) * 0.8)
    th = np.arctan2(yy - 120, xx - 109.5)
    sw = (np.sin(th * 3 + r_ * 0.18) + 1) / 2
    lv = np.clip(5 - r_ / 14 + sw * 1.6, 0, 6).astype(int)
    for i in range(7):
        c.a[portal & (lv == i)] = VOIDG[i]
    c.fill(portal & (r_ < 5), (255, 240, 255, 255))
    # 쐐기돌 + 룬
    ks = m_poly(W, H, [(98, 30), (121, 30), (126, 48), (93, 48)])
    shade(c, ks, STONEG[1:], bevel=1, grad=1, base=0.55)
    outline(c, ks, (2, 2, 4, 255))
    c.pts([(109, 34), (109, 35), (109, 36), (109, 37), (109, 38), (109, 39), (109, 40), (109, 41), (110, 34), (110, 41), (107, 37), (112, 37)], TEALG[5])
    glow(c, m_rect(W, H, (107, 34, 112, 41)) & False, TEALG[4])
    # 계단 + 기둥 횃불
    for k, (x0, x1, y0) in enumerate([(54, 165, 186), (46, 173, 196), (38, 181, 206)]):
        st = m_rect(W, H, (x0, y0, x1, y0 + 9))
        shade(c, st, STONEG[1:], bevel=1, grad=1, base=0.5 - k * 0.05)
        outline(c, st, (2, 2, 4, 255))
    for tx in (36, 176):
        c.rect(tx, 86, 8, 4, IRONG[3]); c.hline(tx, tx + 7, 86, IRONG[5])
        c.rect(tx + 2, 90, 4, 10, WALNUT[3])
        flame(c, tx - 1, 68, 10, 18, R('03201f', '0b6464', '139797', '2dd0c6', '8ef5e6', 'e6fffb'), seed=tx)
    # 이름판
    x, y, w, h = GATE['plaque']
    pl = m_rect(W, H, (x, y, x + w - 1, y + h - 1))
    shade(c, pl, IRONG[:6], bevel=1.5, grad=1, base=0.45)
    inset(c, x + 4, y + 4, w - 8, h - 8, (12, 10, 14, 255), (0, 0, 0, 255), IRONG[3])
    for p in [(x + 1, y + 1), (x + w - 3, y + 1), (x + 1, y + h - 3), (x + w - 3, y + h - 3)]:
        rivet(c, *p, BRASS)
    # 난이도 홈 5개
    o = GATE['difficulty_pips']
    for k in range(o['count']):
        px_ = o['origin'][0] + k * o['step']
        g = m_poly(W, H, [(px_ + 3, o['origin'][1]), (px_ + 6, o['origin'][1] + 3), (px_ + 3, o['origin'][1] + 6), (px_, o['origin'][1] + 3)])
        c.fill(g, (20, 16, 24, 255)); outline(c, g, IRONG[3])
    return c
