"""HUD 프로필 카드, 회전 금화, 의뢰 트래커, 등급별 툴팁 9-slice."""
import math
from gui_lib import *
from items import GOLD


def hud_profile_card():
    W, H = 140, 28
    c = Cv(W, H)
    body = m_rect(W, H, (0, 0, W - 1, H - 1))
    bricks(c, 0, 0, W, H, DSL, bw=10, bh=5, seed=11, mortar=1)
    # 어둡게 덮어 글자 가독성 확보 (반투명 심층암)
    ov = Cv(W, H)
    ov.rect(28, 2, W - 30, H - 4, (10, 10, 14, 170))
    for y in range(H):
        for x in range(W):
            if ov.a[y, x, 3]:
                c.blend(x, y, tuple(int(v) for v in ov.a[y, x]))
    border(c, 0, 0, W, H, DSL[0])
    bevel_box(c, 1, 1, W - 2, H - 2, DSL[5], DSL[1])
    # 청록 스컬크 실선 (아래 테두리 안쪽)
    c.hline(30, W - 4, H - 3, TEALG[2])
    for x in range(32, W - 4, 9):
        c.px(x, H - 3, TEALG[4])
    # 얼굴 칸 (24x24, 테두리는 칭호 색으로 코드에서 틴트 -> 밝은 은색)
    border(c, 1, 1, 26, 26, IRONG[1])
    bevel_box(c, 2, 2, 24, 24, IRONG[6], IRONG[4])
    c.rect(3, 3, 22, 22, (12, 12, 16, 255))
    for x, y in [(1, 1), (25, 1), (1, 25), (25, 25)]:
        c.rect(x, y, 2, 2, GOLD[4])
        c.px(x, y, GOLD[6])
    # 레벨 뱃지 (26x10)
    bx, by = 30, 3
    badge = m_poly(W, H, [(bx + 2, by), (bx + 24, by), (bx + 26, by + 5), (bx + 24, by + 10), (bx + 2, by + 10), (bx, by + 5)])
    shade(c, badge, TEALG[1:5], bevel=1, grad=1, base=0.4)
    outline(c, badge, GOLD[2])
    c.pts([(bx + 2, by + 1), (bx + 3, by + 1)], TEALG[5])
    # 칭호 글자 자리 밑줄
    c.hline(60, W - 5, 13, (*GOLD[3][:3], 120))
    # 경험치 바 트랙 90x6
    tx, ty = 30, 17
    inset(c, tx, ty, 90, 6, (8, 8, 11, 255), (0, 0, 0, 255), DSL[5], edge=DSL[0])
    for x in range(tx + 9, tx + 90, 9):
        c.px(x, ty + 1, (40, 40, 50, 255))
    # 퍼센트 글자 자리 끝 장식
    c.pts([(W - 4, 4), (W - 3, 4), (W - 4, 5)], GOLD[4])
    c.pts([(W - 4, H - 6), (W - 3, H - 6)], GOLD[3])
    return c


def xp_bar_fill():
    """90x4 경험치 채움 (청록 -> 금빛). 코드에서 비율만큼 잘라 그린다."""
    W, H = 90, 4
    c = Cv(W, H)
    a = np.array([0x13, 0x97, 0x97], float)
    b = np.array([0xee, 0xb5, 0x2c], float)
    steps = 9
    for x in range(W):
        t = math.floor(x / W * steps) / (steps - 1)
        col = a * (1 - t) + b * t
        hi = np.clip(col * 1.35 + 20, 0, 255)
        lo = col * 0.65
        c.px(x, 0, (*hi.astype(int), 255))
        c.px(x, 1, (*col.astype(int), 255))
        c.px(x, 2, (*col.astype(int), 255))
        c.px(x, 3, (*lo.astype(int), 255))
    return c


def coin_spin():
    """12x96: 12x12 8프레임 회전 금화."""
    c = Cv(12, 96)
    for k in range(8):
        th = k * math.pi / 4
        f = Cv(12, 12)
        hw = 5.5 * abs(math.cos(th))
        cx = 5.5
        if hw < 1.0:
            m = m_rect(12, 12, (5, 1, 6, 10))
            shade(f, m, GOLD[1:5], bevel=0, grad=1, base=0.5)
        else:
            face = m_ell(12, 12, (cx - hw, 0.5, cx + hw, 11.5))
            shade(f, face, GOLD[1:], bevel=1, grad=1, base=0.55 + 0.1 * math.cos(th))
            if hw > 3:
                inner = m_ell(12, 12, (cx - hw + 2, 2.5, cx + hw - 2, 9.5))
                shade(f, inner, GOLD[2:6], bevel=0, grad=-0.6, base=0.5)
                f.pts([(5, 4), (6, 4), (5, 5), (6, 5), (5, 6), (6, 6), (5, 7), (6, 7)], GOLD[5] if k in (0, 4) else GOLD[4])
            # 옆면 두께
            side = shift(face, 1 if math.sin(th) > 0 else -1, 0) & ~face
            f.fill(side, GOLD[1])
        outline(f, f.mask(), (40, 20, 8, 255))
        if k == 0:
            f.px(3, 3, (255, 255, 230, 255))
            f.px(2, 3, GOLD[6])
            f.px(3, 2, GOLD[6])
        if k == 1:
            f.px(9, 2, (255, 255, 230, 255))
        c.a[k * 12:(k + 1) * 12] = f.a
    return c


def quest_panel():
    """32x32 9-slice (border 4): 반투명 어두운 배너."""
    c = Cv(32, 32)
    c.rect(0, 0, 32, 32, (12, 12, 16, 190))
    border(c, 0, 0, 32, 32, (*DSL[0][:3], 230))
    c.hline(1, 30, 1, (*DSL[4][:3], 200))
    c.vline(1, 1, 30, (*DSL[3][:3], 200))
    c.hline(1, 30, 30, (*DSL[1][:3], 220))
    c.vline(30, 1, 30, (*DSL[1][:3], 220))
    # 왼쪽 청록 액센트 줄 (세로로 반복되어도 이음새 없음)
    c.vline(2, 4, 27, (*TEALG[3][:3], 230))
    return c


def icon_check():
    c = Cv(9, 9)
    pts = [(1, 4), (2, 5), (3, 6), (4, 5), (5, 4), (6, 3), (7, 2)]
    m = np.zeros((9, 9), bool)
    for x, y in pts:
        m[y, x] = True
        m[y + 1, x] = True
    c.fill(m, GREENG[4])
    c.fill(m & ~shift(m, 0, 1), GREENG[5])
    outline(c, m, GREENG[0])
    return c


def icon_pin():
    c = Cv(9, 9)
    head = m_circle(9, 9, 4, 3, 2.6)
    shade(c, head, REDG[1:], bevel=0, grad=1, base=0.55)
    c.pts([(4, 6), (4, 7), (4, 8)], IRONG[4])
    c.px(3, 2, (255, 220, 210, 255))
    outline(c, c.mask(), REDG[0], only_outside_canvas_empty=True)
    return c


# ---- 툴팁 -------------------------------------------------------------
RARITY = {
    'common': dict(main=hx('cbd5e1'), ramp=R('1e242c', '3a4452', '64707f', '97a3b2', 'cbd5e1', 'f1f5f9'), border=6, tint=(14, 16, 20)),
    'rare': dict(main=hx('38bdf8'), ramp=R('06223a', '0b4468', '0e6fa3', '1b98d6', '38bdf8', 'a5e4ff'), border=6, tint=(8, 16, 26)),
    'epic': dict(main=hx('c084fc'), ramp=R('1e0a33', '3e1666', '64269c', '8f45d1', 'c084fc', 'ead2ff'), border=8, tint=(18, 9, 28)),
    'legendary': dict(main=hx('fbbf24'), ramp=R('2a1504', '5c3008', '96560c', 'd08b14', 'fbbf24', 'fff0a8'), border=8, tint=(24, 16, 6)),
}


def tooltip_background(name):
    d = RARITY[name]
    c = Cv(32, 32)
    t = d['tint']
    c.rect(0, 0, 32, 32, (*t, 242))
    b = d['border']
    # 안쪽으로 은은한 등급색 띠 (가장자리에만 균일하게 -> 반복돼도 이음새 없음)
    r = d['ramp']
    border(c, 2, 2, 28, 28, (*r[1][:3], 245))
    border(c, 3, 3, 26, 26, (*[int(t[i] * 0.5 + r[1][i] * 0.5) for i in range(3)], 242))
    return c


def tooltip_frame(name):
    d = RARITY[name]
    r = d['ramp']
    c = Cv(32, 32)
    b = d['border']
    if name == 'common':
        border(c, 0, 0, 32, 32, r[0])
        border(c, 1, 1, 30, 30, r[3])
        c.hline(2, 29, 1, r[4])
        for x, y in [(1, 1), (28, 1), (1, 28), (28, 28)]:
            c.rect(x, y, 3, 3, r[4])
            c.px(x + 1, y + 1, r[5])
    elif name == 'rare':
        border(c, 0, 0, 32, 32, r[0])
        border(c, 1, 1, 30, 30, r[3])
        border(c, 2, 2, 28, 28, r[2])
        c.hline(2, 29, 1, r[4])
        for x, y in [(1, 1), (27, 1), (1, 27), (27, 27)]:
            gm = m_rect(32, 32, (x, y, x + 3, y + 3))
            shade(c, gm, BLUEG[2:], bevel=0, grad=1, base=0.6)
            c.px(x + 1, y + 1, (230, 250, 255, 255))
            border(c, x - 1, y - 1, 6, 6, r[0]) if False else None
    elif name == 'epic':
        border(c, 0, 0, 32, 32, r[0])
        border(c, 1, 1, 30, 30, r[3])
        border(c, 3, 3, 26, 26, r[2])
        c.hline(2, 29, 1, r[4])
        for fx in (False, True):
            for fy in (False, True):
                t = Cv(8, 8)
                m = m_poly(8, 8, [(0, 0), (6, 1), (7, 3), (3, 7), (1, 6)])
                shade(t, m, AMETHG[2:], bevel=1, grad=1, base=0.6)
                t.pts([(1, 1), (2, 1), (1, 2)], AMETHG[6])
                t.px(3, 3, (255, 255, 255, 255))
                a = t.a
                if fx:
                    a = a[:, ::-1]
                if fy:
                    a = a[::-1]
                t.a = a.copy()
                c.paste(t, 24 if fx else 0, 24 if fy else 0)
    else:  # legendary
        border(c, 0, 0, 32, 32, r[0])
        border(c, 1, 1, 30, 30, r[4])
        border(c, 2, 2, 28, 28, r[2])
        border(c, 3, 3, 26, 26, r[1])
        c.hline(2, 29, 1, r[5])
        for fx in (False, True):
            for fy in (False, True):
                t = Cv(9, 9)
                m = m_poly(9, 9, [(0, 0), (9, 0), (9, 2), (4, 3), (3, 4), (2, 9), (0, 9)])
                shade(t, m, r[1:], bevel=1, grad=1, base=0.6)
                gm = m_rect(9, 9, (3, 3, 5, 5))
                shade(t, gm, REDG[2:], bevel=0, grad=1, base=0.6)
                t.px(3, 3, (255, 230, 220, 255))
                t.px(1, 1, r[5])
                a = t.a
                if fx:
                    a = a[:, ::-1]
                if fy:
                    a = a[::-1]
                t.a = a.copy()
                c.paste(t, 23 if fx else 0, 23 if fy else 0)
        # 반짝임 점(모서리)
        c.px(7, 1, (255, 255, 230, 255))
        c.px(1, 7, (255, 255, 230, 255))
    return c
