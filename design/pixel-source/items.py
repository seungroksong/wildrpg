"""1단계 아이템 텍스처 16종 (32x32) + 모드 아이콘.

실행: python3 items.py <출력 폴더>
"""
import sys, os, math
import numpy as np
from px import *

S = 32

# ---- 팔레트 (어두움 -> 밝음, 색상 비틀기) ------------------------------
GOLD = R('2a1308', '5c2b0c', '94500f', 'c98219', 'eeb52c', 'ffe066', 'fff7c2')
GOLD_OL = hx('1e0c06')
IRON = R('14161f', '262a38', '3d4356', '5d6679', '8892a5', 'bfc8d6', 'eef3fa')
DEEP = R('0c0c12', '17171f', '24242f', '35353f', '4a4a55', '62626c')
PARCH = R('4a2a18', '7d4b2a', 'b57c4a', 'd9ac72', 'efd19a', 'fbeccb')
WOOD = R('1f0f0a', '3a1d12', '5c301b', '7e4626', 'a46536', 'c98a4f')
TEAL = R('03201f', '063b3a', '0b6464', '139797', '2dd0c6', '8ef5e6', 'e6fffb')
CYAN = R('0c1440', '153078', '1f5bb3', '2f8fe0', '58c3f5', 'a8ecff', 'f0ffff')
AMETH = R('1d0a33', '3b1563', '612596', '8b3ec4', 'b46ee6', 'dca6ff', 'f6e6ff')
VOID = R('07020f', '160626', '2a0c45', '461468', '6a2296', '9a45c8', 'd294f2')
MOSS = R('0f1f0c', '1d3a14', '2f5a1c', '467d24', '68a12f', '93c63d', 'c9e86a')
STONE = R('17171c', '2a2a31', '43434b', '5f5f68', '7f7f88', 'a3a3ab', 'cbcbd2')
ICE = R('0e2a52', '1c4f8a', '3584c2', '5fb5e6', '98dcf6', 'd2f4ff', 'ffffff')
BASALT = R('0b0a0d', '19161b', '28232a', '39323b', '4c444e', '625963')
LAVA = R('5c0a06', 'a3200a', 'e0520f', 'ff8a1c', 'ffc23d', 'fff09a')
RED = R('2b0508', '5c0b12', '8f1420', 'c42330', 'e8504a', 'ff8f7a')
BLUE = R('0a1233', '15256b', '2242a6', '3a6ee0', '6ea2f5', 'b4d6ff')
PINK = R('3d0a2a', '6e1748', 'a8306a', 'd9558f', 'f28fb8', 'ffd0e2')
CREAM = R('5a4636', '8a7360', 'b8a28a', 'dccbb2', 'f3e8d4', 'fffaf0')
LAV = R('2c2350', '4a3d80', '6f62ad', '978bd2', 'c0b6ec', 'e8e2ff')
WHITE = (255, 255, 255, 255)


def new():
    return Cv(S, S)


# =====================================================================
def gold_coin():
    c = new()
    # 동전 두께(오른쪽 아래로 보이는 옆면)
    side = m_ell(S, S, (4, 5, 28, 29))
    face = m_ell(S, S, (3, 3, 27, 27))
    shade(c, side & ~face | shift(face, 1, 2) & ~face, GOLD[:4], bevel=0, grad=0.6, base=0.35)
    # 옆면 홈(톱니)
    sm = side & ~face
    ys, xs = np.nonzero(sm)
    for y, x in zip(ys, xs):
        if (x + y) % 3 == 0:
            c.px(x, y, GOLD[1])
    # 앞면
    shade(c, face, GOLD[1:], bevel=2, grad=1.0, base=0.55)
    rim_in = m_ell(S, S, (6, 6, 24, 24))
    # 안쪽 움푹한 면(빛 반대)
    shade(c, rim_in, GOLD[1:5], bevel=1.5, grad=-0.5, base=0.42)
    # 테두리 점 장식
    for a in range(0, 360, 30):
        x = 15 + 10.5 * math.cos(math.radians(a))
        y = 15 + 10.5 * math.sin(math.radians(a))
        c.px(int(round(x)), int(round(y)), GOLD[5] if a in (180, 210, 240, 270) else GOLD[2])
    # 가운데 문장: 왕관 (돋을새김)
    em = m_poly(S, S, [(9.5, 19), (9.5, 11), (12.5, 15), (16, 8), (19.5, 15), (22.5, 11), (22.5, 19)])
    em |= m_rect(S, S, (9, 19, 22, 21))
    shade(c, em, GOLD[3:], bevel=1, grad=0.9, base=0.6)
    inner_edge(c, em, GOLD[2], 'br')
    c.pts([(12, 20), (16, 20), (20, 20)], RED[4])
    c.px(16, 20, RED[5])
    for p in [(9, 10), (16, 7), (23, 10)]:
        c.px(*p, GOLD[6])
    sel_outline(c, side | face, GOLD_OL, GOLD[0])
    # 반사광
    c.pts([(7, 9), (8, 8), (9, 7), (8, 9)], GOLD[6])
    sparkle(c, 24, 6, (*GOLD[6][:3], 220))
    return c


# =====================================================================
def gem(c, poly_pts, ramp, rune=None, rune_col=None):
    """면(facet) 보석: 왼쪽 밝게, 오른쪽 어둡게, 가운데 중간."""
    pass


def crystal(c, cx, top, bot, w, ramp, lean=0):
    """육각 기둥 크리스탈. 면 3개(왼/가운데/오른) + 꼭대기 피라미드."""
    hw = w // 2
    tip = top
    shoulder = top + hw + 1
    L = [(cx - hw + lean, shoulder), (cx - hw // 2 + lean, shoulder - 1), (cx - hw // 2, bot), (cx - hw, bot - 1)]
    M = [(cx - hw // 2 + lean, shoulder - 1), (cx + hw // 2 + lean, shoulder - 1), (cx + hw // 2, bot), (cx - hw // 2, bot)]
    Rr = [(cx + hw // 2 + lean, shoulder - 1), (cx + hw + lean, shoulder), (cx + hw, bot - 1), (cx + hw // 2, bot)]
    TL = [(cx + lean, tip), (cx - hw + lean, shoulder), (cx - hw // 2 + lean, shoulder - 1)]
    TM = [(cx + lean, tip), (cx - hw // 2 + lean, shoulder - 1), (cx + hw // 2 + lean, shoulder - 1)]
    TR = [(cx + lean, tip), (cx + hw // 2 + lean, shoulder - 1), (cx + hw + lean, shoulder)]
    full = np.zeros((S, S), bool)
    for pts, i in [(L, 4), (M, 3), (Rr, 1), (TL, 5), (TM, 4), (TR, 2)]:
        m = m_poly(S, S, pts)
        full |= m
        c.fill(m, ramp[i])
    return full


def enhancement_stone():
    c = new()
    # 받침 돌
    base = m_ell(S, S, (4, 21, 27, 29))
    shade(c, base, STONE[1:6], bevel=1.5, grad=1, base=0.45)
    # 크리스탈 3개
    m = crystal(c, 11, 9, 25, 7, CYAN, lean=-1)
    m |= crystal(c, 22, 12, 25, 6, CYAN, lean=1)
    m |= crystal(c, 16, 3, 26, 9, CYAN)
    # 가운데 룬 (발광)
    rune = [(16, 14), (16, 15), (16, 16), (16, 17), (16, 18), (15, 15), (17, 15), (14, 17), (18, 17), (16, 20)]
    c.pts(rune, CYAN[6])
    glow(c, m_poly(S, S, [(14, 14), (18, 14), (18, 20), (14, 20)]) & False, CYAN[5])
    allm = c.mask()
    sel_outline(c, allm, hx('07082a'), hx('162a5c'))
    # 하이라이트
    c.pts([(14, 9), (14, 10), (13, 11), (9, 13), (9, 14)], CYAN[6])
    sparkle(c, 25, 7, (*CYAN[5][:3], 230))
    sparkle(c, 6, 6, (*CYAN[5][:3], 160))
    return c


def legendary_enhancement_stone():
    c = new()
    AMB = R('3a0d1c', '7a1f2a', 'c2452a', 'f07f2a', 'ffbe3b', 'ffe98a', 'fffbe0')
    # 금 받침대 (작은 성배형)
    stand = m_poly(S, S, [(9, 25), (23, 25), (21, 22), (11, 22)])
    stand |= m_rect(S, S, (7, 26, 24, 28))
    shade(c, stand, GOLD[1:], bevel=1.5, grad=1, base=0.5)
    m = crystal(c, 16, 2, 24, 13, AMB)
    # 금 테(띠) 2줄 + 보석
    for y in (12, 18):
        band = m & m_rect(S, S, (0, y, 31, y + 1))
        shade(c, band, GOLD[2:], bevel=0, grad=1.2, base=0.6)
    c.pts([(15, 12), (16, 12), (15, 13), (16, 13)], AMETH[5])
    c.px(15, 12, AMETH[6])
    # 내부 별빛 코어
    core = [(16, 15), (15, 16), (16, 16), (17, 16), (16, 17)]
    c.pts(core, AMB[6])
    # 측면 날개 장식(금 필리그리)
    for sgn in (-1, 1):
        x0 = 16 + sgn * 9
        wing = m_poly(S, S, [(16 + sgn * 6, 20), (x0 + sgn * 2, 14), (x0 + sgn * 3, 17), (16 + sgn * 7, 23)])
        shade(c, wing, GOLD[1:], bevel=1, grad=1, base=0.55)
    allm = c.mask()
    glow(c, allm, AMB[4], radius=1, alpha=70)
    sel_outline(c, allm, hx('240812'), hx('5a1a20'))
    c.pts([(12, 9), (11, 10), (11, 11), (12, 8)], AMB[6])
    sparkle(c, 26, 5, (*GOLD[5][:3], 240), big=True)
    sparkle(c, 5, 10, (*GOLD[5][:3], 200))
    sparkle(c, 27, 24, (*AMETH[5][:3], 200))
    return c


# =====================================================================
def _scroll(c, sheet_ramp, roll_ramp, knob_ramp):
    cx, cy = 15.5, 16
    u = np.array([1, -1]) / math.sqrt(2)
    v = np.array([1, 1]) / math.sqrt(2)
    L, W = 22, 13
    def P(a, b):
        p = np.array([cx, cy]) + u * a + v * b
        return (float(p[0]), float(p[1]))
    sheet = m_poly(S, S, [P(-L / 2, -W / 2), P(L / 2, -W / 2), P(L / 2, W / 2), P(-L / 2, W / 2)])
    shade(c, sheet, sheet_ramp[1:], bevel=1, grad=0.7, base=0.6)
    # 종이 줄글
    for k in (-3, 0, 3):
        line = m_line(S, S, [P(-L / 2 + 4, k), P(L / 2 - 4, k)], 1) & sheet
        c.fill(line & dither(line, k % 2) | (line & False), sheet_ramp[2])
    rolls = np.zeros((S, S), bool)
    for a in (-L / 2, L / 2):
        r = m_line(S, S, [P(a, -W / 2 - 1), P(a, W / 2 + 1)], 5)
        rolls |= r
        shade(c, r, roll_ramp, bevel=2, grad=0.6, base=0.5)
        for b in (-W / 2 - 2.5, W / 2 + 2.5):
            k = m_circle(S, S, *P(a, b), 1.8)
            shade(c, k, knob_ramp, bevel=1, grad=1, base=0.55)
            rolls |= k
    return sheet, rolls, P


def protection_scroll():
    c = new()
    sheet, rolls, P = _scroll(c, PARCH, PARCH[0:5], GOLD[1:])
    # 방패 봉인(밀랍) + 리본
    rib = m_poly(S, S, [P(-1, 2), P(1, 2), P(3, 9), P(1.5, 8), P(0, 10), P(-1.5, 8)])
    shade(c, rib, BLUE[1:], bevel=1, grad=1, base=0.5)
    shield = m_poly(S, S, [(11.5, 12), (20.5, 12), (20.5, 17), (16, 22), (11.5, 17)])
    shade(c, shield, BLUE, bevel=1.5, grad=1, base=0.55)
    inner = m_poly(S, S, [(13.5, 14), (18.5, 14), (18.5, 17), (16, 19.5), (13.5, 17)])
    shade(c, inner, GOLD[2:], bevel=1, grad=1, base=0.55)
    c.pts([(16, 15), (16, 16), (16, 17), (15, 16), (17, 16)], BLUE[1])
    allm = c.mask()
    sel_outline(c, allm, hx('1c0e08'), hx('3a2214'))
    c.pts([(12, 13), (12, 14)], BLUE[5])
    return c


def return_scroll():
    c = new()
    sheet, rolls, P = _scroll(c, PARCH, WOOD[1:], TEAL[2:])
    # 귀환 소용돌이 룬 (청록 발광)
    sw = []
    for i in range(34):
        t = i / 34 * 2.2 * math.pi
        r = 1 + i * 0.16
        sw.append((int(round(16 + r * math.cos(t))), int(round(16 + r * math.sin(t)))))
    for i, p in enumerate(sw):
        c.px(*p, TEAL[3 + min(3, i // 9)])
    c.px(16, 16, TEAL[6])
    allm = c.mask()
    sel_outline(c, allm, hx('120a06'), hx('35200f'))
    sparkle(c, 25, 24, (*TEAL[5][:3], 220))
    sparkle(c, 7, 6, (*TEAL[5][:3], 150))
    return c


# =====================================================================
def soul_protection_vow():
    """영혼 불꽃을 품은 은빛 로켓(목걸이) + 사슬."""
    c = new()
    SOUL = R('04262b', '0a4d52', '128a8a', '27c4bd', '6ef0e0', 'c9fff6', 'ffffff')
    SILV = IRON
    # 사슬
    for i, (x, y) in enumerate([(9, 2), (11, 3), (13, 4), (19, 4), (21, 3), (23, 2), (15, 5), (17, 5)]):
        c.px(x, y, SILV[4] if i % 2 else SILV[3])
    c.pts([(10, 2), (12, 4), (20, 3), (22, 3), (14, 5), (18, 5)], SILV[2])
    # 고리
    c.pts([(15, 6), (16, 6), (15, 7), (16, 7)], SILV[4])
    # 하트형 로켓 몸체
    heart = m_circle(S, S, 11.5, 13.5, 5.6) | m_circle(S, S, 20.5, 13.5, 5.6) | m_poly(S, S, [(6, 15), (26, 15), (16, 27)])
    shade(c, heart, SILV[1:], bevel=2, grad=1, base=0.55)
    win = m_circle(S, S, 12, 14, 3.3) | m_circle(S, S, 20, 14, 3.3) | m_poly(S, S, [(9, 15.5), (23, 15.5), (16, 23)])
    c.fill(win, SOUL[0])
    # 영혼 불꽃
    flame = m_poly(S, S, [(16, 9), (19, 14), (20, 18), (16, 22), (12, 18), (13, 14)])
    flame &= win
    shade(c, flame, SOUL[1:], bevel=1, grad=-0.4, base=0.55, dome=0.8)
    c.pts([(16, 15), (16, 16), (16, 17), (15, 17), (17, 17), (16, 18)], SOUL[6])
    c.pts([(15, 19), (16, 19), (17, 19)], SOUL[5])
    # 테두리 장식 금 리벳
    for p in [(7, 13), (25, 13), (16, 25)]:
        c.px(*p, GOLD[4])
    glow(c, heart, SOUL[4], radius=1, alpha=60)
    sel_outline(c, heart, hx('0a0c16'), hx('22283a'))
    c.pts([(9, 10), (10, 9), (11, 9)], SILV[6])
    sparkle(c, 26, 22, (*SOUL[5][:3], 220))
    return c


# =====================================================================
def _obelisk(c, ramp, side_ramp):
    """소환석 공통 실루엣: 앞면 + 오른쪽 옆면 + 뾰족 머리."""
    front = m_poly(S, S, [(8, 11), (15, 4), (20, 10), (21, 27), (8, 27)])
    side = m_poly(S, S, [(20, 10), (15, 4), (17, 3), (24, 9), (25, 25), (21, 27)])
    shade(c, front, ramp, bevel=1.5, grad=0.9, base=0.6)
    shade(c, side & ~front, side_ramp, bevel=1, grad=0.7, base=0.35)
    # 받침
    base = m_poly(S, S, [(5, 27), (24, 27), (27, 25), (27, 28), (24, 30), (5, 30)])
    shade(c, base, ramp, bevel=1, grad=0.8, base=0.4)
    # 앞면 테두리 홈
    frame = edge_in(erode(front, 2)) & front
    return front, side, base, frame


def _rune(c, col, core, glow_col):
    pts = [(14, 12), (14, 13), (14, 14), (14, 15), (14, 16), (14, 17), (14, 18), (14, 19), (14, 20),
           (12, 14), (13, 15), (16, 14), (15, 15), (12, 19), (13, 18), (16, 19), (15, 18), (14, 22), (14, 23)]
    m = np.zeros((S, S), bool)
    for x, y in pts:
        m[y, x] = True
    glow(c, m, glow_col, radius=1, alpha=110)
    c.fill(m, col)
    c.pts([(14, 15), (14, 16), (14, 17)], core)


def moss_summon_stone():
    c = new()
    front, side, base, _ = _obelisk(c, STONE[1:], STONE[0:5])
    _rune(c, MOSS[5], MOSS[6], MOSS[4])
    # 이끼: 머리와 오른쪽 어깨, 흘러내림
    moss = m_poly(S, S, [(9, 11), (15, 4), (17, 3), (24, 9), (24, 11), (21, 10), (20, 13), (18, 11), (16, 12), (13, 10), (11, 13)])
    moss |= m_rect(S, S, (20, 12, 20, 15)) | m_rect(S, S, (10, 12, 10, 14)) | m_rect(S, S, (23, 10, 23, 13))
    moss |= m_poly(S, S, [(5, 27), (12, 26), (14, 28), (5, 29)])
    shade(c, moss, MOSS[1:], bevel=1, grad=1, base=0.55)
    c.fill(dither(moss & erode(moss), 1), MOSS[4])
    # 작은 덩굴 잎
    c.pts([(7, 22), (7, 23), (6, 24), (8, 21)], MOSS[3])
    c.pts([(26, 18), (26, 19), (27, 20)], MOSS[2])
    # 꽃
    c.px(21, 4, PINK[4]); c.px(22, 5, PINK[3])
    sel_outline(c, c.mask(), hx('0a0f08'), hx('1c2618'))
    return c


def frost_summon_stone():
    c = new()
    FSTONE = R('1a2238', '2b3754', '415173', '5d7093', '8399b7', 'b3c5dc', 'e2ecf7')
    front, side, base, _ = _obelisk(c, FSTONE[1:], FSTONE[0:5])
    _rune(c, ICE[5], ICE[6], ICE[4])
    # 눈 덮인 머리
    snow = m_poly(S, S, [(9, 11), (15, 4), (17, 3), (24, 9), (23, 10), (20, 11), (18, 10), (15, 11), (12, 10), (10, 12)])
    shade(c, snow, ICE[3:], bevel=1, grad=0.6, base=0.75)
    # 얼음 결정 (왼쪽 아래, 오른쪽 위)
    for pts in ([(3, 26), (5, 16), (7, 26)], [(6, 27), (9, 20), (10, 27)], [(24, 16), (29, 9), (27, 19)], [(25, 22), (29, 18), (27, 25)]):
        m = m_poly(S, S, pts)
        shade(c, m, ICE[1:], bevel=1, grad=1, base=0.6)
    sel_outline(c, c.mask(), hx('0a1430'), hx('1d3560'))
    c.pts([(5, 18), (5, 19), (28, 11)], ICE[6])
    sparkle(c, 4, 6, (*ICE[5][:3], 220))
    sparkle(c, 27, 3, (*ICE[5][:3], 160))
    return c


def lava_summon_stone():
    c = new()
    front, side, base, _ = _obelisk(c, BASALT, BASALT[0:5])
    # 세로 줄무늬(현무암 기둥 결)
    for x in (11, 17):
        c.vline(x, 12, 26, BASALT[1])
    # 용암 균열
    cracks = [(9, 15), (10, 16), (11, 16), (12, 17), (12, 18), (13, 19), (19, 13), (18, 14), (18, 15), (19, 16), (20, 17),
              (10, 23), (11, 24), (12, 24), (22, 19), (23, 20), (23, 21), (24, 22), (16, 6), (17, 7), (21, 9), (22, 10)]
    m = np.zeros((S, S), bool)
    for x, y in cracks:
        m[y, x] = True
    glow(c, m, LAVA[2], radius=1, alpha=120)
    c.fill(m, LAVA[3])
    c.pts(cracks[::3], LAVA[5])
    _rune(c, LAVA[4], LAVA[5], LAVA[2])
    # 녹아내리는 용암 방울
    c.pts([(20, 27), (20, 28), (21, 28)], LAVA[3])
    c.px(20, 29, LAVA[2])
    sel_outline(c, c.mask(), hx('050304'), hx('1a1015'))
    # 불씨
    c.px(6, 8, LAVA[4]); c.px(5, 5, LAVA[3]); c.px(26, 4, LAVA[4])
    return c


def void_summon_stone():
    c = new()
    OBS = R('07040d', '120a1d', '1e1230', '2c1b45', '3e2860', '573a80')
    front, side, base, _ = _obelisk(c, OBS, OBS[0:5])
    _rune(c, VOID[5], VOID[6], VOID[4])
    # 떠 있는 엔드 크리스탈 조각 3개
    for pts in ([(4, 9), (6, 6), (8, 9), (6, 12)], [(25, 13), (27, 11), (29, 14), (27, 16)], [(3, 19), (5, 17), (6, 20), (4, 22)]):
        m = m_poly(S, S, pts)
        shade(c, m, AMETH[2:], bevel=1, grad=1, base=0.6)
        glow(c, m, AMETH[4], radius=1, alpha=70)
    # 머리 쪽 균열
    c.pts([(15, 6), (16, 7), (16, 8), (17, 9)], VOID[5])
    sel_outline(c, front | side | m_rect(S, S, (5, 27, 27, 30)) & c.mask(), hx('030106'), hx('1a1028'))
    c.px(6, 7, AMETH[6]); c.px(26, 12, AMETH[6])
    sparkle(c, 26, 26, (*AMETH[5][:3], 200))
    return c


# =====================================================================
def _token(c, rim_ramp, face_ramp):
    """팔각 메달 소환패 + 위쪽 고리와 끈."""
    oct_ = m_poly(S, S, [(10, 5), (21, 5), (27, 11), (27, 22), (21, 28), (10, 28), (4, 22), (4, 11)])
    shade(c, oct_, rim_ramp, bevel=2, grad=1, base=0.55)
    face = erode(oct_, 3)
    shade(c, face, face_ramp, bevel=1.5, grad=-0.6, base=0.45)
    return oct_, face


def mount_token_dire_wolf():
    c = new()
    oct_, face = _token(c, IRON[1:], DEEP[1:])
    # 늑대 머리 정면 (은빛 돋을새김)
    head = m_poly(S, S, [(9, 9), (13, 13), (19, 13), (23, 9), (23, 16), (21, 19), (19, 23), (16, 25), (13, 23), (11, 19), (9, 16)])
    head |= m_poly(S, S, [(8.5, 15), (11, 17), (10.5, 20)]) | m_poly(S, S, [(23.5, 15), (21, 17), (21.5, 20)])
    shade(c, head, IRON[2:], bevel=1, grad=1, base=0.55)
    c.pts([(10, 11), (11, 12), (22, 11), (21, 12)], IRON[1])  # 귀 안쪽
    muzzle = m_poly(S, S, [(14, 18), (18, 18), (18, 22), (16, 24), (14, 22)])
    shade(c, muzzle, IRON[3:], bevel=0.5, grad=1, base=0.6)
    c.pts([(15, 21), (16, 21), (17, 21), (16, 22)], hx('0a0b10'))  # 코
    c.pts([(16, 14), (16, 15), (16, 16)], IRON[3])  # 이마 결
    # 눈(청록 발광)
    for ex in (13, 19):
        c.pts([(ex, 16), (ex + 1, 16)], TEAL[5])
    c.px(13, 16, TEAL[6]); c.px(20, 16, TEAL[6])
    c.pts([(12, 15), (20, 15)], IRON[1])
    # 고리
    ring = m_circle(S, S, 15.5, 3, 2.6) & ~m_circle(S, S, 15.5, 3, 1.2)
    shade(c, ring, GOLD[1:], bevel=0, grad=1, base=0.55)
    # 리벳
    for p in [(8, 9), (23, 9), (8, 24), (23, 24)]:
        c.px(*p, IRON[6])
    sel_outline(c, c.mask(), hx('05060a'), hx('1a1d28'))
    c.pts([(7, 12), (7, 13), (8, 11)], IRON[6])
    return c


def mount_token_cloud_sheep():
    c = new()
    oct_, face = _token(c, GOLD[2:], LAV[2:])
    # 구름 양: 몽글몽글한 몸
    body = m_circle(S, S, 12, 16, 3.6) | m_circle(S, S, 16, 14, 4) | m_circle(S, S, 20, 16, 3.6) | m_circle(S, S, 16, 18, 4)
    shade(c, body, CREAM[1:], bevel=1.5, grad=1, base=0.65)
    # 얼굴
    head = m_ell(S, S, (8, 14, 13, 19))
    shade(c, head, R('3b2a2a', '5b4040', '7a5a58', '9a7a72'), bevel=1, grad=1, base=0.5)
    c.px(9, 16, WHITE); c.px(10, 16, hx('1a1010'))
    c.px(11, 18, PINK[4])  # 볼터치
    # 다리
    for x in (13, 19):
        c.pts([(x, 22), (x, 23)], hx('5b4040'))
    # 별 반짝이
    c.pts([(22, 9), (21, 10), (22, 10), (23, 10), (22, 11)], hx('fff3b0'))
    c.px(22, 10, WHITE)
    # 고리
    ring = m_circle(S, S, 15.5, 3, 2.6) & ~m_circle(S, S, 15.5, 3, 1.2)
    shade(c, ring, GOLD[1:], bevel=0, grad=1, base=0.55)
    sel_outline(c, c.mask(), hx('3a2410'), hx('6a4a20'))
    c.pts([(7, 12), (7, 13), (8, 11)], GOLD[6])
    return c


# =====================================================================
def ancient_relic_chest():
    c = new()
    DW = R('120807', '23110c', '381c12', '52291a', '6e3a24', '8a4d31')
    # 뚜껑 윗면(평행사변형) / 앞면 / 옆면
    top = m_poly(S, S, [(4, 12), (20, 6), (28, 9), (13, 15)])
    lid_front = m_poly(S, S, [(4, 12), (13, 15), (13, 19), (4, 16)])
    lid_side = m_poly(S, S, [(13, 15), (28, 9), (28, 13), (13, 19)])
    body_front = m_poly(S, S, [(4, 17), (13, 20), (13, 29), (4, 26)])
    body_side = m_poly(S, S, [(13, 20), (28, 14), (28, 24), (13, 29)])
    shade(c, top, R('3a1d12', '5c301b', '7e4626', 'a46536', 'c98a4f'), bevel=0.8, grad=0.8, base=0.6)
    shade(c, lid_front | body_front, DW[1:], bevel=0.8, grad=0.6, base=0.55)
    shade(c, lid_side | body_side, DW[0:5], bevel=0.8, grad=0.6, base=0.45)
    # 판자 결
    for y0 in (22, 25):
        c.pts([(5, y0), (8, y0 + 1), (11, y0 + 2)], DW[1])
        c.pts([(15, y0 - 3), (20, y0 - 5), (25, y0 - 7)], DW[0])
    # 금 장식: 모서리 띠, 가운데 띠
    gold = m_line(S, S, [(4, 12), (20, 6)], 1) | m_line(S, S, [(20, 6), (28, 9)], 1) | m_line(S, S, [(4, 12), (13, 15), (28, 9)], 1)
    gold |= m_line(S, S, [(4, 16), (13, 19), (28, 13)], 2)
    gold |= m_line(S, S, [(13, 15), (13, 29)], 1) | m_line(S, S, [(4, 12), (4, 26)], 1) | m_line(S, S, [(28, 9), (28, 24)], 1)
    gold |= m_line(S, S, [(4, 26), (13, 29), (28, 24)], 1)
    gold |= m_line(S, S, [(20, 11), (20, 26)], 1) | m_line(S, S, [(12, 8), (21, 12)], 1)
    shade(c, gold, GOLD[2:], bevel=0, grad=1, base=0.55)
    # 자물쇠판 + 발광 열쇠구멍(청록 룬)
    lock = m_poly(S, S, [(18, 16), (22, 14), (22, 19), (18, 21)])
    shade(c, lock, GOLD[2:], bevel=1, grad=1, base=0.6)
    c.pts([(20, 16), (20, 17), (20, 18)], TEAL[5]); c.px(20, 16, TEAL[6])
    # 뚜껑 틈새로 새는 빛
    leak = m_line(S, S, [(5, 16), (12, 19)], 1) | m_line(S, S, [(14, 18), (27, 13)], 1)
    c.fill(leak & ~gold, TEAL[4])
    glow(c, m_rect(S, S, (17, 4, 22, 7)) & False, TEAL[4])
    sel_outline(c, c.mask(), hx('070303'), hx('22100a'))
    sparkle(c, 25, 4, (*TEAL[5][:3], 230), big=True)
    sparkle(c, 6, 6, (*GOLD[5][:3], 200))
    c.pts([(6, 11), (8, 10)], GOLD[6])
    return c


# =====================================================================
def sculk_eclipse_crown():
    c = new()
    OB = R('05070b', '0b1119', '142030', '1f3045', '2e445c', '415a74')
    # 왕관 몸체: 띠 + 뾰족 5개
    band = m_poly(S, S, [(4, 19), (28, 19), (27, 26), (5, 26)])
    spikes = m_poly(S, S, [(4, 19), (5, 10), (9, 16), (11, 7), (14, 15), (16, 3), (18, 15), (21, 7), (23, 16), (27, 10), (28, 19)])
    shade(c, spikes, OB, bevel=1.2, grad=1, base=0.6)
    shade(c, band, OB, bevel=1.5, grad=0.8, base=0.5)
    # 금 테두리 띠
    g = m_line(S, S, [(4, 19), (28, 19)], 1) | m_line(S, S, [(5, 26), (27, 26)], 1)
    shade(c, g, GOLD[2:], bevel=0, grad=1, base=0.55)
    # 스컬크 청록 보석 (발광)
    for x in (9, 16, 23):
        gm = m_rect(S, S, (x - 1, 21, x + 1, 23))
        glow(c, gm, TEAL[4], radius=1, alpha=110)
        shade(c, gm, TEAL[3:], bevel=0, grad=1, base=0.6)
        c.px(x - 1, 21, TEAL[6])
    # 뾰족 끝 스컬크 촉수 결
    for x, y in [(5, 11), (11, 8), (21, 8), (27, 11)]:
        c.px(x, y, TEAL[4])
    c.pts([(8, 15), (10, 13), (22, 13), (24, 15)], TEAL[2])
    # 가운데 일식 구체: 검은 원 + 금빛 코로나
    cor = m_circle(S, S, 16, 9, 4.6)
    orb = m_circle(S, S, 16, 9, 3.2)
    glow(c, cor, GOLD[4], radius=1, alpha=120)
    c.fill(cor, GOLD[4])
    c.fill(cor & ~shift(cor, 1, 1), GOLD[6])
    c.fill(orb, hx('020205'))
    c.px(15, 8, hx('1a1a2e'))
    c.px(14, 9, hx('101020'))
    sel_outline(c, band | spikes | cor, hx('020306'), hx('101826'))
    c.pts([(6, 12), (6, 13), (12, 9)], OB[5])
    sparkle(c, 26, 4, (*GOLD[5][:3], 230), big=True)
    sparkle(c, 4, 4, (*TEAL[5][:3], 180))
    return c


def void_rift_scythe():
    c = new()
    # 자루 (왼쪽 아래 -> 오른쪽 위)
    handle = m_line(S, S, [(4, 29), (23, 6)], 2)
    shade(c, handle, R('140a1e', '2a1640', '402260', '5c3484', '7a4aa6'), bevel=1, grad=1, base=0.5)
    # 손잡이 감개 (금)
    for t in (0.55, 0.62, 0.69):
        x, y = 4 + (23 - 4) * t, 29 + (6 - 29) * t
        c.pts([(int(x), int(y)), (int(x) + 1, int(y))], GOLD[4])
    # 칼날: 위쪽에서 왼쪽으로 크게 휘어짐
    outer = m_circle(S, S, 16, 17, 14.5) & ~m_circle(S, S, 18, 20.5, 13.5)
    blade = outer & m_poly(S, S, [(23, 6), (4, 0), (0, 0), (0, 14), (6, 16), (15, 6)])
    blade &= ~m_rect(S, S, (0, 15, 31, 31))
    blade |= m_poly(S, S, [(20, 4), (25, 2), (27, 6), (23, 9)])  # 칼날 뿌리
    shade(c, blade, VOID[1:], bevel=1.5, grad=1.1, base=0.55)
    # 칼날 안쪽 날(밝은 연보라)
    edge = blade & ~shift(blade, 0, 1)
    c.fill(edge & blade, AMETH[5])
    # 균열 (분홍빛 발광)
    rift = [(8, 5), (9, 6), (10, 5), (11, 6), (12, 7), (13, 6), (14, 7), (16, 6)]
    m = np.zeros((S, S), bool)
    for x, y in rift:
        m[y, x] = True
    m &= blade
    glow(c, m, hx('ff6ad5'), radius=1, alpha=90)
    c.fill(m, hx('ffb8f0'))
    # 꼭대기 보석
    gm = m_circle(S, S, 24, 5, 1.6)
    shade(c, gm, AMETH[3:], bevel=0, grad=1, base=0.7)
    # 자루 끝 장식
    pommel = m_circle(S, S, 4, 29, 1.8)
    shade(c, pommel, GOLD[2:], bevel=0, grad=1, base=0.6)
    sel_outline(c, c.mask(), hx('05020a'), hx('1c0e2a'))
    sparkle(c, 3, 9, (*AMETH[5][:3], 220))
    sparkle(c, 28, 14, (*hx('ff9ae6')[:3], 180))
    return c


def spore_heart():
    c = new()
    LIME = R('1b3a06', '2f6410', '4a961a', '6fc72a', 'a3f04a', 'e2ff9e')
    heart = m_circle(S, S, 11, 12, 6.5) | m_circle(S, S, 21, 12, 6.5) | m_poly(S, S, [(4.6, 14), (27.4, 14), (16, 28)])
    shade(c, heart, MOSS, bevel=2, grad=1, base=0.55, dome=0.4)
    # 이끼 덩이 무늬
    c.fill(dither(erode(heart, 2), 0) & m_rect(S, S, (0, 20, 31, 31)), MOSS[2])
    # 혈관처럼 뻗은 발광 줄기
    veins = [(16, 13), (16, 14), (16, 15), (16, 16), (15, 17), (14, 18), (13, 19), (17, 17), (18, 18), (19, 19), (16, 18),
             (16, 19), (16, 20), (16, 21), (15, 12), (14, 11), (13, 10), (17, 12), (18, 11), (19, 10)]
    m = np.zeros((S, S), bool)
    for x, y in veins:
        m[y, x] = True
    glow(c, m, LIME[4], radius=1, alpha=80)
    c.fill(m, LIME[4])
    # 심장 코어
    core = m_circle(S, S, 16, 15, 2)
    shade(c, core, LIME[2:], bevel=0, grad=1, base=0.75)
    c.px(15, 14, WHITE)
    # 작은 버섯 갓 2개
    for x, y, ramp in [(9, 8, RED), (23, 9, R('5a3a1a', '8a5a2a', 'b9834a', 'dcae72'))]:
        cap = m_ell(S, S, (x - 3, y - 2, x + 3, y + 1))
        shade(c, cap, ramp[1:], bevel=1, grad=1, base=0.6)
        c.pts([(x, y + 2), (x, y + 3)], CREAM[3])
    c.pts([(8, 7), (10, 8)], WHITE)
    # 떠다니는 포자
    for x, y in [(4, 4), (27, 4), (29, 20), (3, 22), (22, 27)]:
        c.px(x, y, (*LIME[4][:3], 220))
    sel_outline(c, c.mask() & ~m_rect(S, S, (0, 0, 31, 31)) | heart | m_rect(S, S, (5, 5, 27, 11)) & c.mask(), hx('081404'), hx('183010'))
    c.pts([(7, 9), (8, 8)], MOSS[6])
    return c


# =====================================================================
ITEMS = {
    'gold_coin': gold_coin,
    'enhancement_stone': enhancement_stone,
    'legendary_enhancement_stone': legendary_enhancement_stone,
    'protection_scroll': protection_scroll,
    'return_scroll': return_scroll,
    'soul_protection_vow': soul_protection_vow,
    'moss_summon_stone': moss_summon_stone,
    'frost_summon_stone': frost_summon_stone,
    'lava_summon_stone': lava_summon_stone,
    'void_summon_stone': void_summon_stone,
    'mount_token_dire_wolf': mount_token_dire_wolf,
    'mount_token_cloud_sheep': mount_token_cloud_sheep,
    'ancient_relic_chest': ancient_relic_chest,
    'sculk_eclipse_crown': sculk_eclipse_crown,
    'void_rift_scythe': void_rift_scythe,
    'spore_heart': spore_heart,
}


def mod_icon():
    """64x64 모드 아이콘: 금화 2배 확대 + 심층암 배경 + 청록 테두리."""
    c = Cv(64, 64)
    bg = m_rect(64, 64, (2, 2, 61, 61))
    shade(c, bg, DEEP, bevel=3, grad=0.8, base=0.45)
    inner = m_rect(64, 64, (6, 6, 57, 57))
    shade(c, inner, R('0b0f16', '111823', '172232', '1f2d40'), bevel=2, grad=-0.6, base=0.5)
    c.fill(edge_in(m_rect(64, 64, (4, 4, 59, 59))), TEAL[2])
    for x, y in [(4, 4), (59, 4), (4, 59), (59, 59)]:
        c.rect(x - 1, y - 1, 3, 3, GOLD[4])
    coin = gold_coin().img().resize((64, 64), 0)
    arr = np.array(coin)
    m = arr[..., 3] > 0
    c.a[m] = arr[m]
    return c


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, fn in ITEMS.items():
        fn().save(os.path.join(out, k + '.png'))
    mod_icon().save(os.path.join(out, '_icon.png'))
