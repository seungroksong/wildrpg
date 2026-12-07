"""옷장: wardrobe_velvet_screen.png (512x256)."""
from gui_lib import *
from gui_shop import tab_icon, GOLD_ICON, DULL

BX, BY, BW, BH = 36, 26, 340, 220
SLOT_COLS = [128, 164]
SLOT_ROWS = [22, 64, 106, 148]
PARTS = ['head', 'face', 'back', 'tail', 'aura', 'footsteps', 'weapon', 'title']
WARDROBE = {
    'region': [0, 0, 412, 256],
    'body': [BX, BY, BW, BH],
    'viewport': [14, 14, 104, 192],
    'part_slots': {p: [SLOT_COLS[i % 2], SLOT_ROWS[i // 2], 26, 26] for i, p in enumerate(PARTS)},
    'collection_panel': [198, 14, 128, 192],
    'set_bar': [204, 152, 116, 6],
    'toggles': [[204, 168, 24, 12], [204, 186, 24, 12]],
    'tabs_anchor': [-30, 20], 'tab_step': 30,
    'extras': {
        'slot_hover': [416, 0, 26, 26], 'slot_selected': [442, 0, 26, 26],
        'part_icons': {'origin': [416, 28], 'size': 16, 'cols': 4, 'order': PARTS},
        'toggle_off': [416, 62, 24, 12], 'toggle_on': [440, 62, 24, 12], 'set_bar_fill': [466, 62, 4, 6],
        'rotate_left': [416, 76, 12, 8], 'rotate_right': [428, 76, 12, 8],
        'tab_inactive': [416, 88, 28, 28], 'tab_hover': [444, 88, 28, 28], 'tab_active': [416, 118, 32, 28],
        'tab_icons_unlit': {'origin': [416, 150], 'size': 16, 'cols': 5, 'order': ['all', 'favorite', 'set', 'new', 'shop']},
        'tab_icons_lit': {'origin': [416, 166], 'size': 16, 'cols': 5, 'order': ['all', 'favorite', 'set', 'new', 'shop']},
    },
}
CURTAIN = R('140108', '2a030e', '450817', '640f22', '84182f', 'a6263e', 'c43a52')
STAGE = R('07040a', '0e0814', '160d1f', '1f132b', '2a1a39')
CREAMP = R('5a4636', '8a7360', 'b8a28a', 'dccbb2', 'f3e8d4', 'fbf3e4', 'fffaf0')


def rel(x, y):
    return BX + x, BY + y


def curtain(c, x, y, w, h, tie_y, flip=False):
    for xx in range(w):
        for yy in range(h):
            # 묶은 곳에서 폭이 좁아짐
            d = abs(yy - tie_y) / max(tie_y, h - tie_y)
            width = w * (0.45 + 0.55 * min(1, d * 1.4))
            lx = xx if not flip else w - 1 - xx
            if lx > width:
                continue
            s = np.sin(lx / 4.0 * np.pi + yy * 0.02)
            v = 3.2 + s * 1.4 - (lx / max(width, 1)) * 1.0
            i = int(np.floor(v + (0.5 if (xx + yy) % 2 else 0)))
            c.px(x + xx, y + yy, CURTAIN[max(1, min(6, i))])
    m = np.zeros((c.h, c.w), bool)
    m[y:y + h, x:x + w] = c.a[y:y + h, x:x + w, 3] > 0
    outline(c, m, CURTAIN[0], only_outside_canvas_empty=True)
    # 금 끈
    tx = x + (2 if not flip else w - 14)
    c.rect(tx, y + tie_y - 1, 12, 3, BRASS[4])
    c.hline(tx, tx + 11, y + tie_y - 1, BRASS[6])
    c.hline(tx, tx + 11, y + tie_y + 1, BRASS[2])
    tassel(c, tx + (10 if not flip else 0), y + tie_y + 1)


def tassel(c, x, y):
    c.pts([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], BRASS[5])
    m = m_poly(c.w, c.h, [(x - 1, y + 2), (x + 2, y + 2), (x + 3, y + 9), (x - 2, y + 9)])
    shade(c, m, BRASS[1:], bevel=0, grad=1, base=0.55)
    for k in range(-1, 3):
        c.px(x + k, y + 9, BRASS[2])


def sconce(c, x, y):
    """18x34 벽 촛대."""
    plate = m_ell(c.w, c.h, (x + 4, y + 14, x + 13, y + 33))
    shade(c, plate, BRASS[1:], bevel=1, grad=1, base=0.5)
    c.rect(x + 1, y + 20, 16, 2, BRASS[3])
    c.hline(x + 1, x + 16, y + 20, BRASS[5])
    for cx in (x + 2, x + 13):
        c.rect(cx, y + 10, 3, 10, CREAMP[5])
        c.vline(cx + 2, y + 10, y + 19, CREAMP[3])
        c.px(cx + 1, y + 9, (40, 30, 20, 255))
        flame(c, cx - 1, y + 2, 5, 8, EMBER, seed=cx)
        c.px(cx + 1, y + 7, EMBER[6])
    outline(c, c.mask() & m_rect(c.w, c.h, (x - 1, y - 1, x + 18, y + 34)), (30, 14, 4, 255), only_outside_canvas_empty=True)


def wardrobe_screen():
    c = Cv(512, 256)
    # 호두나무 본체
    planks(c, BX, BY, BW, BH, WALNUT, plank=8, seed=51, vertical=True, base=(2, 3, 3, 4))
    border(c, BX, BY, BW, BH, WALNUT[0])
    bevel_box(c, BX + 1, BY + 1, BW - 2, BH - 2, WALNUT[5], WALNUT[1])
    # 안쪽 금 테
    border(c, BX + 7, BY + 7, BW - 14, BH - 14, BRASS[3])
    border(c, BX + 8, BY + 8, BW - 16, BH - 16, WALNUT[0])
    velvet(c, BX + 9, BY + 9, BW - 18, BH - 18, VELVET, period=9)
    # 뷰포트 (무대)
    vx, vy = rel(14, 14)
    vw, vh = 104, 192
    c.rect(vx, vy, vw, vh, STAGE[1])
    # 위에서 내려오는 조명
    for yy in range(vh):
        half = 10 + yy * 0.32
        for xx in range(vw):
            dx = abs(xx - vw / 2)
            if dx < half:
                k = 1 - dx / half
                lvl = 1 + k * 2.2 * (1 - yy / vh * 0.4)
                i = int(lvl + (0.5 if (xx + yy) % 2 else 0))
                c.px(vx + xx, vy + yy, STAGE[min(4, i)])
    # 받침대
    ped = m_ell(512, 256, (vx + 18, vy + vh - 30, vx + vw - 19, vy + vh - 12))
    side = m_ell(512, 256, (vx + 18, vy + vh - 26, vx + vw - 19, vy + vh - 6)) & ~ped
    shade(c, side, WALNUT[1:], bevel=0, grad=1, base=0.4)
    shade(c, ped, R('2a1a39', '3a2650', '4d3466', '624480', '7a5898'), bevel=1, grad=1, base=0.55)
    c.fill(edge_in(ped) & ~shift(ped, 0, 1), BRASS[4])
    c.fill(edge_in(side | ped) & ~shift(side | ped, 0, -1), BRASS[2])
    # 뷰포트 금 액자
    border(c, vx - 2, vy - 2, vw + 4, vh + 4, (30, 14, 4, 255))
    m = m_rect(512, 256, (vx - 1, vy - 1, vx + vw, vy + vh)) & ~m_rect(512, 256, (vx, vy, vx + vw - 1, vy + vh - 1))
    c.fill(m, BRASS[4])
    c.hline(vx - 1, vx + vw, vy - 1, BRASS[6])
    for x, y in [(vx - 3, vy - 3), (vx + vw - 2, vy - 3), (vx - 3, vy + vh - 2), (vx + vw - 2, vy + vh - 2)]:
        m = m_rect(512, 256, (x, y, x + 4, y + 4))
        shade(c, m, BRASS[1:], bevel=1, grad=1, base=0.6)
        c.px(x + 2, y + 2, VELVET[5])
    # 부위 슬롯 8칸
    for i, p in enumerate(PARTS):
        sx, sy = rel(SLOT_COLS[i % 2], SLOT_ROWS[i // 2])
        ring = m_rect(512, 256, (sx - 2, sy - 2, sx + 27, sy + 27)) & ~m_rect(512, 256, (sx, sy, sx + 25, sy + 25))
        shade(c, ring, BRASS[1:], bevel=1, grad=1, base=0.55)
        border(c, sx - 3, sy - 3, 32, 32, (30, 14, 4, 255))
        inset(c, sx, sy, 26, 26, STAGE[2], STAGE[0], STAGE[4])
        for x, y in [(sx - 2, sy - 2), (sx + 26, sy - 2), (sx - 2, sy + 26), (sx + 26, sy + 26)]:
            c.rect(x, y, 2, 2, BRASS[6])
    # 슬롯 사이 금 장식선
    for y in SLOT_ROWS:
        a, b = rel(156, y + 13)
        c.hline(a - 1, a + 6, b, BRASS[3])
        c.px(a + 2, b - 1, BRASS[5])
    # 컬렉션 패널 (크림 양피지)
    px0, py0 = rel(198, 14)
    parchment(c, px0, py0, 128, 192, CREAMP, seed=52, edge=2)
    border(c, px0 - 1, py0 - 1, 130, 194, BRASS[3])
    border(c, px0 - 2, py0 - 2, 132, 196, (30, 14, 4, 255))
    # 머리띠
    hb = m_rect(512, 256, (px0, py0, px0 + 127, py0 + 15))
    shade(c, hb, VELVET[2:], bevel=0, grad=0.6, base=0.5)
    c.hline(px0, px0 + 127, py0 + 15, BRASS[4])
    c.hline(px0, px0 + 127, py0 + 16, BRASS[2])
    # 목록 줄
    for k in range(9):
        y = py0 + 30 + k * 13
        for x in range(px0 + 6, px0 + 122, 2):
            c.px(x, y, CREAMP[2])
    # 세트 진행 바 트랙
    sx, sy = rel(204, 152)
    inset(c, sx, sy, 116, 6, (40, 22, 26, 255), (20, 8, 10, 255), CREAMP[5], edge=(30, 14, 4, 255))
    for k in range(1, 4):
        c.vline(sx + k * 29, sy, sy + 5, (90, 60, 50, 255))
    # 토글 자리 홈
    for (tx, ty, _, _) in WARDROBE['toggles']:
        ax, ay = rel(tx, ty)
        c.rect(ax - 1, ay - 1, 26, 14, CREAMP[3])
    # ---- 돌출: 휘장(위), 커튼(양옆), 촛대 --------------------------------
    for (x0, flip) in [(22, False), (368, True)]:
        curtain(c, x0, 16, 24, 230, 120, flip)
    # 위 휘장 (반원 늘어짐 + 술 장식)
    vx0, vx1 = 20, 392
    for x in range(vx0, vx1):
        seg = (x - vx0) % 62
        sag = int(10 * np.sin(seg / 62 * np.pi))
        for y in range(4, 22 + sag):
            s = np.sin(seg / 62 * np.pi * 3)
            v = 3 + s * 0.8 - (y - 4) / 30
            i = int(v + (0.5 if (x + y) % 2 else 0))
            c.px(x, y, CURTAIN[max(1, min(6, i))])
        c.px(x, 22 + sag, BRASS[4])
        c.px(x, 23 + sag, BRASS[2] if x % 2 else BRASS[3])
        if x % 3 == 0:
            c.px(x, 24 + sag, BRASS[3])
    # 휘장 위 막대
    rod = m_rect(512, 256, (16, 1, 395, 4))
    shade(c, rod, BRASS[1:], bevel=1, grad=1, base=0.5)
    for ex in (14, 394):
        knob = m_circle(512, 256, ex, 2.5, 3)
        shade(c, knob, BRASS[1:], bevel=1, grad=1, base=0.6)
    outline(c, rod | m_circle(512, 256, 14, 2.5, 3) | m_circle(512, 256, 394, 2.5, 3), (30, 14, 4, 255), only_outside_canvas_empty=True)
    for tx in range(vx0 + 61, vx1 - 10, 62):
        tassel(c, tx, 6)
    sconce(c, 2, 200)
    sconce(c, 392, 200)
    # ---- 부가 스프라이트 --------------------------------------------------
    e = WARDROBE['extras']
    x, y, w, h = e['slot_hover']
    c.rect(x, y, w, h, (255, 210, 120, 50)); border(c, x, y, w, h, BRASS[5])
    x, y, w, h = e['slot_selected']
    c.rect(x, y, w, h, (255, 210, 120, 80)); border(c, x, y, w, h, BRASS[6]); border(c, x + 1, y + 1, w - 2, h - 2, BRASS[4])
    ox, oy = e['part_icons']['origin']
    for i, p in enumerate(PARTS):
        c.paste(part_icon(p), ox + (i % 4) * 16, oy + (i // 4) * 16)
    for key, on in [('toggle_off', False), ('toggle_on', True)]:
        x, y, w, h = e[key]
        c.paste(toggle(on), x, y)
    x, y, w, h = e['set_bar_fill']
    for yy, i in enumerate([5, 4, 3, 3, 2, 1]):
        c.hline(x, x + w - 1, y + yy, AMETHG[i])
    for key, d in [('rotate_left', -1), ('rotate_right', 1)]:
        x, y, w, h = e[key]
        pts = [(x + 6 + d * k, y + 4 + j) for k in range(-4, 5) for j in range(-(4 - abs(k - d * 2) // 2), 1) if False]
        arr = m_poly(512, 256, [(x + (11 if d > 0 else 0), y + 4), (x + (5 if d > 0 else 6), y), (x + (5 if d > 0 else 6), y + 8)])
        arr |= m_rect(512, 256, ((x + 1, y + 3, x + 6, y + 5) if d > 0 else (x + 5, y + 3, x + 10, y + 5)))
        c.fill(arr, BRASS[5]); c.fill(edge_in(arr) & ~shift(arr, 0, 1), BRASS[3])
    for key, w, active, bright in [('tab_inactive', 28, False, 0), ('tab_hover', 28, False, 1), ('tab_active', 32, True, 0)]:
        x, y, _, _ = e[key]
        t = Cv(w, 28)
        tab(t, 0, 0, w, 28, CURTAIN, active)
        if bright:
            m = t.a[..., 3] > 0
            t.a[m] = np.clip(t.a[m].astype(int) + [20, 10, 12, 0], 0, 255)
        c.paste(t, x, y)
    for row, lit in [(150, False), (166, True)]:
        for i, k in enumerate(['all', 'favorite', 'set', 'new', 'shop']):
            c.paste(ward_tab_icon(k, lit), 416 + i * 16, row)
    return c


def toggle(on):
    c = Cv(24, 12)
    m = m_rect(24, 12, (1, 1, 22, 10)) & ~m_rect(24, 12, (1, 1, 1, 1)) & ~m_rect(24, 12, (22, 1, 22, 1)) & ~m_rect(24, 12, (1, 10, 1, 10)) & ~m_rect(24, 12, (22, 10, 22, 10))
    shade(c, m, (GREENG if on else R('1a1a1e', '2c2c32', '44444c', '5c5c66'))[:5], bevel=1, grad=-0.6, base=0.45)
    knob = m_rect(24, 12, ((13, 2, 21, 9) if on else (2, 2, 10, 9)))
    shade(c, knob, BRASS[1:], bevel=1, grad=1, base=0.6)
    outline(c, m, (16, 8, 4, 255))
    return c


def part_icon(p):
    c = Cv(16, 16)
    rp = CREAMP[1:]
    if p == 'head':  # 왕관
        m = m_poly(16, 16, [(2, 12), (2, 5), (5, 8), (8, 3), (11, 8), (14, 5), (14, 12)])
    elif p == 'face':  # 안경
        m = (m_circle(16, 16, 4.5, 8, 3) & ~m_circle(16, 16, 4.5, 8, 1.6)) | (m_circle(16, 16, 11.5, 8, 3) & ~m_circle(16, 16, 11.5, 8, 1.6)) | m_rect(16, 16, (7, 7, 8, 7))
    elif p == 'back':  # 날개
        m = m_poly(16, 16, [(8, 5), (1, 2), (0, 7), (3, 12), (8, 9)]) | m_poly(16, 16, [(8, 5), (15, 2), (15, 7), (12, 12), (8, 9)])
    elif p == 'tail':  # 꼬리
        m = m_line(16, 16, [(2, 13), (6, 12), (10, 9), (12, 5), (11, 2)], 3)
    elif p == 'aura':  # 고리 + 별빛
        m = (m_ell(16, 16, (1, 9, 14, 14)) & ~m_ell(16, 16, (3, 10, 12, 13))) | m_rect(16, 16, (7, 2, 8, 6)) | m_rect(16, 16, (5, 4, 10, 4))
    elif p == 'footsteps':  # 발자국 2개
        m = m_ell(16, 16, (2, 7, 6, 13)) | m_ell(16, 16, (9, 2, 13, 8)) | m_rect(16, 16, (3, 5, 3, 5)) | m_rect(16, 16, (5, 5, 5, 5)) | m_rect(16, 16, (10, 0, 10, 0)) | m_rect(16, 16, (12, 0, 12, 0))
    elif p == 'weapon':  # 검
        m = m_line(16, 16, [(3, 12), (13, 2)], 2) | m_line(16, 16, [(2, 9), (6, 13)], 1) | m_rect(16, 16, (1, 13, 2, 14))
    else:  # title: 명판
        m = m_rect(16, 16, (1, 5, 14, 10)) | m_rect(16, 16, (0, 6, 15, 9))
    shade(c, m, rp, bevel=1, grad=1, base=0.55)
    c.a[c.a[..., 3] > 0, 3] = 170  # 빈 칸용 반투명 고스트
    return c


def ward_tab_icon(kind, lit):
    c = Cv(16, 16)
    ramp = GOLD_ICON if lit else DULL
    if kind == 'all':  # 옷걸이
        m = m_poly(16, 16, [(8, 6), (15, 12), (15, 13), (1, 13), (1, 12)]) & ~m_poly(16, 16, [(8, 8), (12, 12), (4, 12)])
        m |= m_rect(16, 16, (7, 3, 8, 6)) | m_rect(16, 16, (8, 2, 10, 3))
    elif kind == 'favorite':  # 별
        pts = []
        for k in range(10):
            r = 7 if k % 2 == 0 else 3
            a = np.radians(-90 + k * 36)
            pts.append((7.5 + r * np.cos(a), 8 + r * np.sin(a)))
        m = m_poly(16, 16, pts)
    elif kind == 'set':  # 보석 3개
        m = m_poly(16, 16, [(4, 2), (7, 5), (4, 8), (1, 5)]) | m_poly(16, 16, [(12, 2), (15, 5), (12, 8), (9, 5)]) | m_poly(16, 16, [(8, 7), (11, 10), (8, 14), (5, 10)])
    elif kind == 'new':  # 반짝
        m = m_poly(16, 16, [(8, 1), (10, 6), (15, 8), (10, 10), (8, 15), (6, 10), (1, 8), (6, 6)])
    else:  # shop: 동전 주머니
        m = m_ell(16, 16, (2, 5, 14, 15)) | m_poly(16, 16, [(5, 2), (11, 2), (9, 6), (7, 6)])
    shade(c, m, ramp, bevel=1, grad=1, base=0.55)
    outline(c, m, (20, 10, 6, 255) if lit else (16, 12, 10, 255))
    return c
