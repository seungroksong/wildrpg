"""상점: shop_stall_screen.png (512x256) + shop_widgets.png (256x256)."""
from gui_lib import *
from items import GOLD

AWN_RED = R('2e0509', '540b14', '7e1420', 'a51f2c', 'c8323a', 'e05650')
AWN_CRM = R('5a4636', '8a7360', 'b8a28a', 'dccbb2', 'f3e8d4', 'fffaf0')

BX, BY, BW, BH = 20, 34, 320, 210
SHOP = {
    'body': [BX, BY, BW, BH],
    'region': [0, 0, 360, 256],
    'title_sign': [124, 0, 112, 18],
    'grid': {'origin': [10, 18], 'card': [48, 52], 'gap': 2, 'cols': 4, 'rows': 3},
    'scroll_track': [211, 18, 6, 160],
    'detail_panel': [221, 18, 89, 160],
    'detail_icon': [245, 23, 40, 40],
    'detail_total': [226, 142, 80, 12],
    'status_bar': [10, 184, 300, 18],
    'quick_sell_slot': [289, 184, 18, 18],
    'tabs_anchor': [-27, 22],
    'tab_step': 30,
}


def wood_body(c):
    planks(c, BX, BY, BW, BH, OAK, plank=7, seed=21)
    border(c, BX, BY, BW, BH, OAK[0])
    bevel_box(c, BX + 1, BY + 1, BW - 2, BH - 2, OAK[5], OAK[1])
    # 모서리 황동
    corner_cap(c, BX, BY)
    corner_cap(c, BX + BW - 9, BY, flip_x=True)
    corner_cap(c, BX, BY + BH - 9, flip_y=True)
    corner_cap(c, BX + BW - 9, BY + BH - 9, flip_x=True, flip_y=True)


def rel(x, y):
    return BX + x, BY + y


def shop_screen():
    c = Cv(512, 256)
    wood_body(c)
    # 상품 그리드 바탕 (양피지)
    gx, gy = rel(8, 16)
    parchment(c, gx, gy, 202, 164, seed=22)
    border(c, gx - 1, gy - 1, 204, 166, OAK[0])
    bevel_box(c, gx - 2, gy - 2, 206, 168, OAK[1], OAK[5])
    # 카드 자리 희미한 칸 (카드가 없을 때도 정돈돼 보이게)
    for r_ in range(3):
        for k in range(4):
            x0, y0 = rel(10 + k * 50, 18 + r_ * 54)
            for (xx, yy) in [(x0 + 1, y0 + 1), (x0 + 46, y0 + 1), (x0 + 1, y0 + 50), (x0 + 46, y0 + 50)]:
                c.px(xx, yy, PARCH[2])
    # 스크롤 트랙
    sx, sy = rel(211, 18)
    inset(c, sx, sy, 6, 160, OAK[1], OAK[0], OAK[4])
    for y in range(sy + 4, sy + 158, 8):
        c.px(sx + 2, y, OAK[2]); c.px(sx + 3, y, OAK[2])
    # 상세 패널
    dx, dy = rel(221, 16)
    parchment(c, dx, dy, 91, 164, seed=23)
    border(c, dx - 1, dy - 1, 93, 166, OAK[0])
    bevel_box(c, dx - 2, dy - 2, 95, 168, OAK[1], OAK[5])
    # 확대 아이콘 액자 (40x40)
    ix, iy = rel(245, 23)
    border(c, ix - 2, iy - 2, 44, 44, OAK[0])
    m = m_rect(512, 256, (ix - 1, iy - 1, ix + 40, iy + 40)) & ~m_rect(512, 256, (ix + 1, iy + 1, ix + 38, iy + 38))
    shade(c, m, BRASS[1:], bevel=0, grad=1, base=0.55)
    inset(c, ix + 1, iy + 1, 38, 38, (0x2c, 0x1c, 0x12, 255), (0x12, 0x0a, 0x06, 255), PARCH[2])
    for x, y in [(ix - 1, iy - 1), (ix + 39, iy - 1), (ix - 1, iy + 39), (ix + 39, iy + 39)]:
        c.rect(x, y, 2, 2, BRASS[5])
    # 등급 배지 자리 / 이름 밑줄 / 설명 줄
    c.hline(dx + 6, dx + 84, dy + 64, PARCH[2])
    for k in range(5):
        y = dy + 80 + k * 9
        for x in range(dx + 6, dx + 85, 2):
            c.px(x, y, PARCH[3])
    # 총 가격 칸
    tx, ty = rel(226, 142)
    inset(c, tx, ty, 80, 12, PARCH[2], PARCH[1], PARCH[5])
    # 하단 상태 바 (보유 코인 + 빠른 판매)
    bx, by = rel(10, 184)
    inset(c, bx, by, 300, 18, (0x24, 0x12, 0x09, 255), OAK[0], OAK[4])
    c.hline(bx + 2, bx + 297, by + 2, (0x30, 0x19, 0x0d, 255))
    # 코인 자리 장식
    for x in (bx + 3, bx + 4):
        c.px(x, by + 8, BRASS[4])
    # 빠른 판매 칸 (점선 테두리)
    qx, qy = rel(289, 184)
    c.rect(qx, qy, 18, 18, (0x1a, 0x0d, 0x07, 255))
    for i in range(18):
        if i % 3 != 2:
            for p in [(qx + i, qy), (qx + i, qy + 17), (qx, qy + i), (qx + 17, qy + i)]:
                c.px(*p, BRASS[3])
    c.pts([(qx + 8, qy + 6), (qx + 9, qy + 6), (qx + 8, qy + 7), (qx + 9, qy + 7), (qx + 7, qy + 8), (qx + 10, qy + 8),
           (qx + 8, qy + 11), (qx + 9, qy + 11)], (*BRASS[2][:3], 200))
    # 판매칸 왼쪽 구분 기둥
    c.vline(qx - 4, by + 2, by + 15, OAK[0])
    c.vline(qx - 3, by + 2, by + 15, OAK[4])

    # ---- 차양(어닝) + 들보 -----------------------------------------
    beam = (8, 4, 344, 6)
    planks(c, beam[0], beam[1], beam[2], beam[3], WALNUT, plank=6, seed=24)
    border(c, beam[0], beam[1], beam[2], beam[3], OAK[0])
    ay0, ay1 = 10, 40
    stripe = 12
    for x in range(10, 350):
        k = ((x - 10) // stripe) % 2
        ramp = AWN_RED if k == 0 else AWN_CRM
        # 위쪽 그늘 -> 아래쪽 밝게, 줄 가장자리 접힘 음영
        local = (x - 10) % stripe
        for y in range(ay0, ay1 + 1):
            t = (y - ay0) / (ay1 - ay0)
            i = 2 + t * 2.2 - (0.8 if local in (0, stripe - 1) else 0) + (0.5 if local in (3, 4) else 0)
            i = int(i + (0.5 if (x + y) % 2 else 0))
            c.px(x, y, ramp[max(1, min(5, i))])
        # 물결 끝
        mid = (local - (stripe - 1) / 2) / ((stripe - 1) / 2)
        drop = int(round(3.5 * (1 - mid * mid)))
        for y in range(ay1 + 1, ay1 + 1 + drop):
            c.px(x, y, ramp[3 if y < ay1 + drop else 2])
        c.px(x, ay1 + 1 + drop, ramp[0])
    c.hline(10, 349, ay0, OAK[0])
    c.vline(9, ay0, ay1 + 2, OAK[0])
    c.vline(350, ay0, ay1 + 2, OAK[0])
    # 차양 아래 그림자 (본체 위)
    for x in range(BX + 1, BX + BW - 1):
        for y in range(ay1 + 2, ay1 + 6):
            if c.a[y, x, 3] and y > ay1 + 1:
                pass
    # 들보 끝 걸이 + 랜턴
    for lx in (8, 344):
        c.rect(lx + 4, 2, 4, 3, IRONG[2])
        chain(c, lx + 5, 41, 52)
        lantern(c, lx, 52)
    # 제목 간판 (나무 + 황동)
    sx, sy, sw, sh = SHOP['title_sign']
    planks(c, sx, sy, sw, sh, OAK, plank=6, seed=25, base=(3, 4, 4, 5))
    border(c, sx, sy, sw, sh, OAK[0])
    bevel_box(c, sx + 1, sy + 1, sw - 2, sh - 2, OAK[6], OAK[2])
    c.rect(sx + 6, sy + 4, sw - 12, sh - 8, (0x3a, 0x1d, 0x10, 255))
    border(c, sx + 5, sy + 3, sw - 10, sh - 6, BRASS[3])
    for x, y in [(sx + 2, sy + 2), (sx + sw - 4, sy + 2), (sx + 2, sy + sh - 4), (sx + sw - 4, sy + sh - 4)]:
        rivet(c, x, y)
    return c


# =====================================================================
def card(state):
    W, H = 48, 52
    c = Cv(W, H)
    pr = PARCH if state != 'locked' else R('2a2420', '3a322b', '4a4038', '5a4e44', '6a5d51', '7a6b5e', '8a7a6c')
    parchment(c, 0, 0, W, H, pr, seed=31, edge=2)
    frame_col = {'normal': OAK[2], 'hover': BRASS[4], 'selected': BRASS[5], 'locked': (40, 34, 30, 255), 'deal': REDG[3]}[state]
    border(c, 0, 0, W, H, OAK[0])
    border(c, 1, 1, W - 2, H - 2, frame_col)
    if state in ('selected',):
        border(c, 2, 2, W - 4, H - 4, BRASS[3])
        for x, y in [(1, 1), (W - 4, 1), (1, H - 4), (W - 4, H - 4)]:
            m = m_rect(W, H, (x, y, x + 2, y + 2))
            shade(c, m, TEALG[2:], bevel=0, grad=1, base=0.6)
    if state == 'hover':
        c.hline(2, W - 3, 2, BRASS[6])
    # 아이콘 칸 20x20
    ic = (0x2c, 0x1c, 0x12, 255) if state != 'locked' else (18, 16, 15, 255)
    inset(c, 14, 4, 20, 20, ic, (0x12, 0x0a, 0x06, 255), pr[5])
    # 이름 칸 밑줄 / 가격 줄
    c.hline(5, W - 6, 37, pr[2])
    c.hline(5, W - 6, 38, pr[5])
    # 가격 리본 자리
    m = m_rect(W, H, (6, 41, W - 7, 48))
    shade(c, m, (OAK if state != 'locked' else pr)[2:6], bevel=0, grad=0.8, base=0.4)
    c.pts([(5, 44), (5, 45), (W - 6, 44), (W - 6, 45)], OAK[1])
    if state == 'deal':
        c.hline(2, W - 3, 2, REDG[4])
    return c


def tab_icon(kind, lit):
    c = Cv(16, 16)
    ramp = GOLD_ICON if lit else DULL
    if kind == 'deals':  # 할인 꼬리표
        m = m_poly(16, 16, [(2, 6), (7, 1), (14, 1), (14, 8), (9, 14)])
        shade(c, m, ramp, bevel=1, grad=1, base=0.55)
        c.pts([(11, 4), (12, 4), (11, 5), (12, 5)], (20, 10, 6, 255))
        c.pts([(6, 9), (7, 8), (8, 7), (9, 6)], ramp[1])
    elif kind == 'gear':  # 검
        m = m_poly(16, 16, [(13, 1), (15, 1), (15, 3), (7, 11), (5, 9)])
        m |= m_line(16, 16, [(3, 9), (7, 13)], 2)
        m |= m_line(16, 16, [(1, 14), (4, 11)], 2)
        shade(c, m, ramp, bevel=1, grad=1, base=0.6)
    elif kind == 'boss':  # 소환석
        m = m_poly(16, 16, [(4, 6), (8, 1), (12, 6), (12, 14), (4, 14)])
        shade(c, m, ramp, bevel=1, grad=1, base=0.5)
        c.pts([(8, 6), (8, 7), (8, 8), (8, 9), (8, 10), (7, 8), (9, 8)], (TEALG[5] if lit else DULL[4]))
    elif kind == 'mount':  # 말굽
        m = m_circle(16, 16, 8, 8, 6.5) & ~m_circle(16, 16, 8, 9, 3.4) & ~m_rect(16, 16, (5, 11, 10, 15))
        shade(c, m, ramp, bevel=1, grad=1, base=0.55)
        for p in [(3, 6), (3, 10), (13, 6), (13, 10), (5, 3), (11, 3)]:
            c.px(*p, ramp[1])
    elif kind == 'relic':  # 유물함
        m = m_rect(16, 16, (2, 6, 13, 14))
        lid = m_ell(16, 16, (2, 2, 13, 9)) & m_rect(16, 16, (0, 0, 15, 6))
        shade(c, m | lid, ramp, bevel=1, grad=1, base=0.5)
        c.hline(2, 13, 7, ramp[1])
        c.pts([(7, 9), (8, 9), (7, 10), (8, 10)], (TEALG[5] if lit else DULL[4]))
    outline(c, c.mask(), (20, 10, 6, 255) if lit else (16, 12, 10, 255), only_outside_canvas_empty=True)
    return c


GOLD_ICON = R('5c2b0c', '94500f', 'c98219', 'eeb52c', 'ffe066', 'fff7c2')
DULL = R('2a1f18', '4a3a2e', '6a5646', '86705e', 'a08a76', 'b8a490')


def button(w, h, state, ramp=None):
    ramp = ramp or {'normal': GREENG, 'hover': GREENG, 'pressed': GREENG, 'disabled': R('1a1a1e', '2c2c32', '44444c', '5c5c66', '74747e', '8c8c96')}[state]
    c = Cv(w, h)
    m = m_rect(w, h, (1, 1, w - 2, h - 2))
    base = {'normal': 0.5, 'hover': 0.68, 'pressed': 0.35, 'disabled': 0.45}[state]
    shade(c, m, ramp, bevel=2 if state != 'pressed' else 0.8, grad=0.9 if state != 'pressed' else -0.6, base=base)
    border(c, 0, 0, w, h, (10, 8, 6, 255))
    trim = BRASS if state != 'disabled' else DULL
    c.hline(2, w - 3, 1, trim[5] if state == 'hover' else trim[4])
    for x, y in [(1, 1), (w - 3, 1), (1, h - 3), (w - 3, h - 3)]:
        c.rect(x, y, 2, 2, trim[4])
    if state == 'pressed':
        c.hline(1, w - 2, 1, ramp[0])
    return c


def lock_icon():
    c = Cv(12, 14)
    shackle = m_ell(12, 14, (2, 0, 9, 9)) & ~m_ell(12, 14, (4, 2, 7, 8)) & m_rect(12, 14, (0, 0, 11, 6))
    shade(c, shackle, IRONG[2:], bevel=0, grad=1, base=0.55)
    body = m_rect(12, 14, (1, 6, 10, 13))
    shade(c, body, GOLD_ICON, bevel=1, grad=1, base=0.55)
    c.pts([(5, 8), (6, 8), (5, 9), (6, 9), (5, 10)], (20, 10, 6, 255))
    outline(c, c.mask(), (16, 8, 4, 255), only_outside_canvas_empty=True)
    return c


def coin_icon(s):
    c = Cv(s, s)
    m = m_ell(s, s, (0, 0, s - 1, s - 1))
    shade(c, m, GOLD_ICON, bevel=1, grad=1, base=0.6)
    e = edge_in(m)
    yy, xx = np.mgrid[0:s, 0:s]
    c.a[e & (xx + yy >= s - 1)] = GOLD_ICON[0]
    c.a[e & (xx + yy < s - 1)] = GOLD_ICON[3]
    mid = s // 2
    for y in range(2, s - 2):
        c.px(mid, y, GOLD_ICON[2])
    c.px(mid - 1, 2, GOLD_ICON[5])
    return c


def ribbon():
    c = Cv(30, 11)
    m = m_poly(30, 11, [(0, 0), (30, 0), (27, 5), (30, 10), (0, 10), (3, 5)])
    shade(c, m, REDG, bevel=1, grad=1, base=0.55)
    c.hline(4, 25, 1, REDG[5])
    c.hline(4, 25, 9, REDG[1])
    return c


def rarity_chip(ramp):
    c = Cv(26, 9)
    m = m_poly(26, 9, [(2, 0), (24, 0), (26, 4), (24, 8), (2, 8), (0, 4)])
    shade(c, m, ramp, bevel=1, grad=1, base=0.45)
    c.hline(3, 22, 1, ramp[-1])
    return c


def thumb(hover):
    c = Cv(6, 20)
    m = m_rect(6, 20, (0, 0, 5, 19))
    shade(c, m, BRASS[1:], bevel=1.5, grad=1, base=0.65 if hover else 0.5)
    for y in (8, 10, 12):
        c.hline(1, 4, y, BRASS[1])
    border(c, 0, 0, 6, 20, (30, 16, 6, 255))
    return c


def sell_slot_hover():
    c = Cv(18, 18)
    c.rect(0, 0, 18, 18, (255, 220, 120, 70))
    border(c, 0, 0, 18, 18, BRASS[5])
    return c


def shop_widgets():
    from gui_hud import RARITY
    c = Cv(256, 256)
    for i, st in enumerate(['normal', 'hover', 'selected', 'locked', 'deal']):
        c.paste(card(st), i * 48, 0)
    c.paste(ribbon(), 0, 54)
    c.paste(lock_icon(), 32, 54)
    c.paste(coin_icon(9), 46, 54)
    c.paste(coin_icon(7), 56, 54)
    c.paste(thumb(False), 66, 54)
    c.paste(thumb(True), 72, 54)
    for i, k in enumerate(['common', 'rare', 'epic', 'legendary']):
        c.paste(rarity_chip(RARITY[k]['ramp']), i * 26, 76)
    for i, st in enumerate(['normal', 'hover', 'disabled']):
        c.paste(button(84, 20, st), i * 84, 88)
    c.paste(button(84, 20, 'pressed'), 0, 108)
    QTY = R('1f0f0a', '3a1d12', '5c301b', '7e4626', 'a46536', 'c98a4f')
    for i, st in enumerate(['normal', 'hover', 'pressed']):
        c.paste(button(20, 14, st, QTY), 84 + i * 20, 108)
    c.paste(button(20, 14, 'disabled'), 144, 108)
    c.paste(sell_slot_hover(), 164, 108)
    # 탭
    TAB = R('1a0d07', '2e170c', '472412', '603219', '7a4322', '96562d', 'b06c3b')
    t = Cv(26, 28); tab(t, 0, 0, 26, 28, TAB, False); c.paste(t, 0, 130)
    t = Cv(26, 28); tab(t, 0, 0, 26, 28, TAB, False); c.paste(t, 26, 130)
    c.a[130:158, 26:52][c.a[130:158, 26:52, 3] > 0] = np.clip(c.a[130:158, 26:52][c.a[130:158, 26:52, 3] > 0].astype(int) + [18, 12, 6, 0], 0, 255)
    t = Cv(30, 28); tab(t, 0, 0, 30, 28, TAB, True); c.paste(t, 52, 130)
    for i, k in enumerate(['deals', 'gear', 'boss', 'mount', 'relic']):
        c.paste(tab_icon(k, False), i * 16, 160)
        c.paste(tab_icon(k, True), i * 16, 176)
    return c


WIDGETS = {
    'card_normal': [0, 0, 48, 52], 'card_hover': [48, 0, 48, 52], 'card_selected': [96, 0, 48, 52],
    'card_locked': [144, 0, 48, 52], 'card_deal': [192, 0, 48, 52],
    'card_icon_slot': [14, 4, 20, 20], 'card_name_y': 28, 'card_price_box': [6, 41, 36, 8],
    'deal_ribbon': [0, 54, 30, 11], 'lock_icon': [32, 54, 12, 14], 'coin_9': [46, 54, 9, 9], 'coin_7': [56, 54, 7, 7],
    'scroll_thumb': [66, 54, 6, 20], 'scroll_thumb_hover': [72, 54, 6, 20],
    'rarity_common': [0, 76, 26, 9], 'rarity_rare': [26, 76, 26, 9], 'rarity_epic': [52, 76, 26, 9], 'rarity_legendary': [78, 76, 26, 9],
    'buy_normal': [0, 88, 84, 20], 'buy_hover': [84, 88, 84, 20], 'buy_disabled': [168, 88, 84, 20], 'buy_pressed': [0, 108, 84, 20],
    'qty_normal': [84, 108, 20, 14], 'qty_hover': [104, 108, 20, 14], 'qty_pressed': [124, 108, 20, 14], 'qty_disabled': [144, 108, 20, 14],
    'sell_slot_hover': [164, 108, 18, 18],
    'tab_inactive': [0, 130, 26, 28], 'tab_hover': [26, 130, 26, 28], 'tab_active': [52, 130, 30, 28],
    'tab_icons_unlit': {'origin': [0, 160], 'size': 16, 'order': ['deals', 'gear', 'boss', 'mount', 'relic']},
    'tab_icons_lit': {'origin': [0, 176], 'size': 16, 'order': ['deals', 'gear', 'boss', 'mount', 'relic']},
}
