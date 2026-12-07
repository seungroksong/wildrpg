"""대장간: forge_deepslate_screen.png (512x256)."""
from gui_lib import *
from gui_shop import button

BX, BY, BW, BH = 24, 44, 300, 200
FORGE = {
    'region': [0, 0, 348, 256],
    'body': [BX, BY, BW, BH],
    'title_plaque': [99, 26, 150, 18],
    'portrait': [282, 2, 58, 64],
    'altar_panel': [10, 12, 142, 176],
    'big_slot': [61, 24, 40, 40],
    'support_slots': [[35, 146, 22, 22], [105, 146, 22, 22]],
    'stat_box': [162, 16, 126, 52],
    'prob_bar': [164, 86, 122, 10],
    'cost_box': [164, 110, 122, 22],
    'forge_button': [169, 150, 110, 26],
    'extras': {
        'big_slot_hover': [360, 0, 40, 40], 'small_slot_hover': [402, 0, 22, 22],
        'prob_success': [360, 44, 4, 10], 'prob_keep': [366, 44, 4, 10], 'prob_down': [372, 44, 4, 10],
        'warn_icon': [380, 44, 9, 9],
        'button_normal': [360, 58, 110, 26], 'button_hover': [360, 86, 110, 26],
        'button_pressed': [360, 114, 110, 26], 'button_disabled': [360, 142, 110, 26],
        'hammer_frames': {'origin': [360, 172], 'size': [32, 32], 'count': 3},
    },
}

FIRE_BTN = R('2a0603', '5c1006', '962008', 'c8400c', 'ec6a16', 'ffa040')


def rel(x, y):
    return BX + x, BY + y


def anvil(c, x, y):
    """52x30 모루."""
    W = c.w
    H = c.h
    m = m_poly(W, H, [(x, y), (x + 40, y), (x + 52, y + 2), (x + 44, y + 7), (x + 34, y + 8), (x + 34, y + 10),
                      (x + 30, y + 12), (x + 30, y + 20), (x + 38, y + 24), (x + 38, y + 29), (x + 8, y + 29),
                      (x + 8, y + 24), (x + 16, y + 20), (x + 16, y + 12), (x + 12, y + 10), (x + 12, y + 8), (x + 4, y + 7)])
    shade(c, m, IRONG[:6], bevel=1.5, grad=1, base=0.45)
    c.hline(x + 1, x + 40, y, IRONG[5])
    c.hline(x + 2, x + 38, y + 1, IRONG[4])
    outline(c, m, (4, 4, 6, 255), only_outside_canvas_empty=False)
    # 붉게 달아오른 표면
    for k in range(10, 30, 3):
        c.px(x + k, y + 3, EMBER[3])
    return m


def portrait(c, x, y, w, h):
    # 아치형 철 테
    outer = m_rect(c.w, c.h, (x, y + 12, x + w - 1, y + h - 1)) | m_ell(c.w, c.h, (x, y, x + w - 1, y + 26))
    inner = m_rect(c.w, c.h, (x + 5, y + 16, x + w - 6, y + h - 6)) | m_ell(c.w, c.h, (x + 5, y + 5, x + w - 6, y + 28))
    shade(c, outer & ~inner, IRONG[:6], bevel=1.5, grad=1, base=0.5)
    # 배경: 화로 불빛
    yy, xx = np.mgrid[0:c.h, 0:c.w]
    for i, col in enumerate(EMBER[:4]):
        band = inner & (yy >= y + h - 6 - (4 - i) * 14) & (yy < y + h - 6 - (3 - i) * 14 + 14)
    shade(c, inner, R('1a0503', '3a0a05', '5c1408', '86240c', 'b23a10'), bevel=0, grad=-1.4, base=0.45, light=np.array([0, -1]))
    cx = x + w // 2
    # 대장장이: 두건, 얼굴, 수염, 고글
    face = m_ell(c.w, c.h, (cx - 9, y + 16, cx + 9, y + 38))
    SKIN = R('3a1a10', '6a3420', '9a5634', 'c47c50', 'e0a070')
    shade(c, face, SKIN, bevel=1, grad=1, base=0.55)
    hood = m_ell(c.w, c.h, (cx - 11, y + 12, cx + 11, y + 28)) & m_rect(c.w, c.h, (0, 0, c.w - 1, y + 21))
    shade(c, hood, R('120c0a', '241a14', '3a2a20', '503a2c'), bevel=1, grad=1, base=0.5)
    goggles = m_rect(c.w, c.h, (cx - 9, y + 22, cx + 9, y + 25))
    c.fill(goggles, IRONG[1])
    for gx in (cx - 6, cx + 3):
        g = m_rect(c.w, c.h, (gx, y + 22, gx + 3, y + 25))
        shade(c, g, R('0b3a3a', '139797', '2dd0c6', '8ef5e6'), bevel=0, grad=1, base=0.55)
        c.px(gx, y + 22, (230, 255, 250, 255))
    beard = m_poly(c.w, c.h, [(cx - 10, y + 28), (cx + 10, y + 28), (cx + 9, y + 40), (cx + 4, y + 50), (cx, y + 53), (cx - 4, y + 50), (cx - 9, y + 40)])
    BEARD = R('1a0a04', '3a1a08', '6a320e', '944a16', 'b8662a')
    shade(c, beard, BEARD, bevel=1, grad=1, base=0.5)
    for k in range(-6, 7, 3):
        c.vline(cx + k, y + 33, y + 44 - abs(k), BEARD[1])
    c.pts([(cx - 3, y + 31), (cx - 2, y + 31), (cx - 1, y + 31), (cx, y + 31), (cx + 1, y + 31), (cx + 2, y + 31)], BEARD[0])  # 입
    # 어깨(가죽 앞치마)
    sh = m_poly(c.w, c.h, [(x + 5, y + h - 6), (cx - 12, y + 44), (cx + 12, y + 44), (x + w - 6, y + h - 6)]) & inner & ~beard
    shade(c, sh, LEATHER, bevel=1, grad=1, base=0.5)
    for k in (8, 14):
        c.px(cx - k, y + 50, BRASS[4]); c.px(cx + k, y + 50, BRASS[4])
    # 테 장식
    border_m = outer
    outline(c, border_m, (4, 4, 6, 255), only_outside_canvas_empty=True)
    for p in [(x + 2, y + h - 4), (x + w - 4, y + h - 4), (cx - 1, y + 1)]:
        rivet(c, *p, BRASS)


def brazier(c, x, y):
    """30x58 화로대: 위로 불꽃."""
    # 다리
    for lx in (x + 7, x + 21):
        c.rect(lx, y + 40, 2, 18, IRONG[1])
        c.vline(lx, y + 40, y + 57, IRONG[3])
    c.rect(x + 9, y + 50, 12, 2, IRONG[2])
    bowl = m_poly(c.w, c.h, [(x, y + 28), (x + 29, y + 28), (x + 25, y + 40), (x + 4, y + 40)])
    shade(c, bowl, IRONG[:6], bevel=1, grad=1, base=0.45)
    outline(c, bowl, (4, 4, 6, 255))
    c.hline(x + 1, x + 28, y + 28, EMBER[4])
    flame(c, x + 2, y, 26, 28, EMBER, seed=x)
    flame(c, x + 8, y + 10, 14, 18, R('7a1406', 'e8560c', 'ff8c1a', 'ffc040', 'fff0a0', 'ffffff'), seed=x + 1)
    for sx, sy in [(x + 3, y + 2), (x + 25, y + 6), (x + 14, y - 2)]:
        c.px(sx, sy, EMBER[5])


def forge_screen():
    c = Cv(512, 256)
    # 본체
    bricks(c, BX, BY, BW, BH, DSL, bw=14, bh=7, seed=41, mortar=0)
    border(c, BX, BY, BW, BH, (2, 2, 4, 255))
    bevel_box(c, BX + 1, BY + 1, BW - 2, BH - 2, DSL[6], DSL[1])
    # 바닥 쪽 불빛 번짐 (테두리 아래 벽돌)
    for x in range(BX + 2, BX + BW - 2):
        for y in range(BY + BH - 7, BY + BH - 1):
            if (x + y) % 2 == 0:
                c.blend(x, y, (*EMBER[2][:3], 70))
    # 모루 제단 패널
    ax, ay = rel(10, 12)
    inset(c, ax, ay, 142, 176, (0x0e, 0x0e, 0x13, 255), (0, 0, 0, 255), DSL[5], edge=(2, 2, 4, 255))
    bricks(c, ax + 2, ay + 2, 138, 172, R('08080b', '0d0d12', '121218', '17171e', '1d1d25'), bw=10, bh=5, seed=42)
    # 큰 슬롯 + 룬 고리
    sx, sy = rel(61, 24)
    ring = m_circle(512, 256, sx + 19.5, sy + 19.5, 27) & ~m_circle(512, 256, sx + 19.5, sy + 19.5, 25.5)
    c.fill(ring, (*EMBER[2][:3], 255))
    for k in range(0, 360, 45):
        rx = sx + 19.5 + 26.2 * np.cos(np.radians(k))
        ry = sy + 19.5 + 26.2 * np.sin(np.radians(k))
        c.rect(int(rx) - 1, int(ry) - 1, 3, 3, EMBER[4])
        c.px(int(rx), int(ry), EMBER[6])
    border(c, sx - 2, sy - 2, 44, 44, (2, 2, 4, 255))
    m = m_rect(512, 256, (sx - 1, sy - 1, sx + 40, sy + 40)) & ~m_rect(512, 256, (sx + 1, sy + 1, sx + 38, sy + 38))
    shade(c, m, IRONG[1:], bevel=0, grad=1, base=0.5)
    inset(c, sx + 1, sy + 1, 38, 38, (0x16, 0x10, 0x0e, 255), (0, 0, 0, 255), IRONG[3])
    # 모루
    anvil(c, *rel(55, 82))
    # 망치 걸이 대신 불티
    for p in [rel(40, 76), rel(118, 70), rel(124, 96), rel(30, 104)]:
        c.px(*p, EMBER[5])
    # 보조 슬롯 2칸 + 희미한 그림(강화석 / 주문서)
    for i, (x0, y0) in enumerate([(35, 146), (105, 146)]):
        px_, py_ = rel(x0, y0)
        border(c, px_ - 1, py_ - 1, 24, 24, (2, 2, 4, 255))
        inset(c, px_, py_, 22, 22, (0x16, 0x10, 0x0e, 255), (0, 0, 0, 255), IRONG[3])
        ghost = (70, 60, 56, 255)
        if i == 0:
            c.fill(m_poly(512, 256, [(px_ + 11, py_ + 4), (px_ + 16, py_ + 9), (px_ + 14, py_ + 17), (px_ + 8, py_ + 17), (px_ + 6, py_ + 9)]), ghost)
        else:
            c.fill(m_rect(512, 256, (px_ + 6, py_ + 5, px_ + 15, py_ + 16)), ghost)
            c.hline(px_ + 5, px_ + 16, py_ + 4, (90, 78, 70, 255))
            c.hline(px_ + 5, px_ + 16, py_ + 17, (90, 78, 70, 255))
    # 연결 사슬 장식 (보조 슬롯 -> 모루)
    for x0 in (46, 116):
        chain(c, rel(x0, 0)[0], rel(0, 118)[1], rel(0, 144)[1], IRONG)
    # 오른쪽 정보 패널 (철판)
    px0, py0 = rel(158, 12)
    m = m_rect(512, 256, (px0, py0, px0 + 133, py0 + 175))
    shade(c, m, R('101219', '181b24', '20242f', '292e3b'), bevel=1.5, grad=0.6, base=0.55)
    border(c, px0, py0, 134, 176, (2, 2, 4, 255))
    for x, y in [(px0 + 2, py0 + 2), (px0 + 130, py0 + 2), (px0 + 2, py0 + 172), (px0 + 130, py0 + 172)]:
        rivet(c, x, y, IRONG)
    # 능력치 상자
    bx, by = rel(162, 16)
    inset(c, bx, by, 126, 52, (0x0a, 0x0b, 0x10, 255), (0, 0, 0, 255), IRONG[2])
    for k in range(3):
        for x in range(bx + 4, bx + 122, 2):
            c.px(x, by + 17 + k * 13, (30, 33, 44, 255))
    # 화살표 자리 (→)
    # 확률 바 트랙
    tx, ty = rel(164, 86)
    inset(c, tx, ty, 122, 10, (0x06, 0x06, 0x08, 255), (0, 0, 0, 255), IRONG[3], edge=(2, 2, 4, 255))
    # 비용 상자
    cx_, cy_ = rel(164, 110)
    inset(c, cx_, cy_, 122, 22, (0x0a, 0x0b, 0x10, 255), (0, 0, 0, 255), IRONG[2])
    c.vline(cx_ + 61, cy_ + 3, cy_ + 18, (30, 33, 44, 255))
    # 버튼 받침 홈
    fx, fy = rel(167, 148)
    inset(c, fx, fy, 114, 30, (0x06, 0x06, 0x08, 255), (0, 0, 0, 255), IRONG[3])
    # ---- 바깥 돌출: 사슬 + 제목판, 초상화, 화로 -------------------------
    for chx in (112, 234):
        chain(c, chx, 0, 28)
    tx, ty, tw, th = FORGE['title_plaque']
    m = m_rect(512, 256, (tx, ty, tx + tw - 1, ty + th - 1))
    shade(c, m, IRONG[:6], bevel=1.5, grad=1, base=0.4)
    border(c, tx, ty, tw, th, (2, 2, 4, 255))
    inset(c, tx + 5, ty + 4, tw - 10, th - 8, (0x14, 0x0c, 0x0a, 255), (0, 0, 0, 255), IRONG[3])
    for x, y in [(tx + 2, ty + 2), (tx + tw - 4, ty + 2), (tx + 2, ty + th - 4), (tx + tw - 4, ty + th - 4)]:
        rivet(c, x, y, BRASS)
    for chx in (112, 234):
        c.rect(chx - 1, ty - 2, 4, 3, IRONG[4])
    portrait(c, *FORGE['portrait'])
    brazier(c, 2, 190)
    brazier(c, 314, 190)
    # ---- 부가 스프라이트 --------------------------------------------------
    e = FORGE['extras']
    x, y, w, h = e['big_slot_hover']
    c.rect(x, y, w, h, (255, 170, 60, 60)); border(c, x, y, w, h, EMBER[5])
    x, y, w, h = e['small_slot_hover']
    c.rect(x, y, w, h, (255, 170, 60, 60)); border(c, x, y, w, h, EMBER[5])
    for key, ramp in [('prob_success', GREENG), ('prob_keep', YELLOWG), ('prob_down', REDG)]:
        x, y, w, h = e[key]
        for yy in range(h):
            i = [5, 4, 4, 3, 3, 3, 3, 2, 2, 1][yy]
            c.hline(x, x + w - 1, y + yy, ramp[i])
    x, y, _, _ = e['warn_icon']
    m = m_poly(512, 256, [(x + 4, y), (x + 8, y + 8), (x, y + 8)])
    c.fill(m, YELLOWG[4]); outline(c, m, YELLOWG[0])
    c.vline(x + 4, y + 3, y + 5, (20, 10, 0, 255)); c.px(x + 4, y + 7, (20, 10, 0, 255))
    for key, st in [('button_normal', 'normal'), ('button_hover', 'hover'), ('button_pressed', 'pressed'), ('button_disabled', 'disabled')]:
        x, y, w, h = e[key]
        c.paste(button(w, h, st, FIRE_BTN if st != 'disabled' else None), x, y)
        if st != 'disabled':
            # 망치 문양
            hx_, hy_ = x + 8, y + 8
            c.rect(hx_, hy_, 8, 5, IRONG[4]); c.hline(hx_, hx_ + 7, hy_, IRONG[6])
            c.rect(hx_ + 3, hy_ + 5, 2, 6, WALNUT[4])
    ox, oy = e['hammer_frames']['origin']
    for k, ang in enumerate([-40, -10, 22]):
        hammer(c, ox + k * 32, oy, ang)
    return c


def hammer(c, x, y, ang):
    t = Cv(32, 32)
    a = np.radians(ang)
    # 손잡이: 아래 피벗(16,28)에서 위로
    px_, py_ = 18, 29
    tipx, tipy = px_ + 17 * np.sin(a), py_ - 17 * np.cos(a)
    m = m_line(32, 32, [(px_, py_), (tipx, tipy)], 2)
    shade(t, m, WALNUT, bevel=0, grad=1, base=0.6)
    # 머리
    hx_, hy_ = tipx, tipy
    ux, uy = np.cos(a), np.sin(a)
    vx, vy = np.sin(a), -np.cos(a)
    pts = [(hx_ - ux * 7 - vx * 2, hy_ - uy * 7 - vy * 2), (hx_ + ux * 7 - vx * 2, hy_ + uy * 7 - vy * 2),
           (hx_ + ux * 7 + vx * 4, hy_ + uy * 7 + vy * 4), (hx_ - ux * 7 + vx * 4, hy_ - uy * 7 + vy * 4)]
    head = m_poly(32, 32, pts)
    shade(t, head, IRONG[1:], bevel=1, grad=1, base=0.55)
    outline(t, t.mask(), (4, 4, 6, 255))
    c.paste(t, x, y)
