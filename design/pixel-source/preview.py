"""인게임처럼 꾸민 미리보기 그림 (2배 GUI 크기 + 마크 한글 글꼴 느낌의 unifont).

사용: python3 design/pixel-source/preview.py <출력 폴더>
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
from px import up
from items import ITEMS
from gui_hud import *
from gui_shop import shop_screen, shop_widgets, SHOP, WIDGETS, BX as SBX, BY as SBY
from gui_forge import forge_screen, FORGE, BX as FBX, BY as FBY
from gui_wardrobe import wardrobe_screen, WARDROBE, BX as WBX, BY as WBY, PARTS
from gui_codex import skill_tree_codex, daily_quest_board, boss_bestiary_tome, dungeon_gate_entry, SKILL, QUEST, BESTIARY
from gui_boss import bossbar_themes, boss_emblems, BOSSBAR, EMBLEMS

K = 2  # GUI 배율
FONT = ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf', 16)
ITEM = {k: fn().img() for k, fn in ITEMS.items()}
NAMES = {
    'gold_coin': '모험가 금화', 'enhancement_stone': '장비 강화석', 'legendary_enhancement_stone': '전설 장비 강화석',
    'protection_scroll': '대장장이 보호 주문서', 'return_scroll': '귀환 두루마리', 'soul_protection_vow': '영혼 보호 서약',
    'moss_summon_stone': '이끼 거신 소환석', 'frost_summon_stone': '서리 술사 소환석', 'lava_summon_stone': '용암 전갈 소환석',
    'void_summon_stone': '수호기사 소환석', 'mount_token_dire_wolf': '흑철 늑대 소환패', 'mount_token_cloud_sheep': '구름 양 소환패',
    'ancient_relic_chest': '미지의 고대 유물함', 'sculk_eclipse_crown': '스컬크 일식 왕관', 'void_rift_scythe': '공허 균열 낫',
    'spore_heart': '거신의 포자 심장',
}


def big(img):
    return up(img, K)


def text(im, xy, s, col=(255, 255, 255), shadow=True, center=False, scale=1):
    d = ImageDraw.Draw(im)
    x, y = xy
    if center:
        w = d.textlength(s, font=FONT)
        x -= w / 2
    if shadow:
        sc = tuple(int(c * 0.25) for c in col[:3])
        d.text((x + 2, y + 2), s, font=FONT, fill=sc)
    d.text((x, y), s, font=FONT, fill=col)


def paste(dst, src, x, y):
    dst.alpha_composite(src, (int(x), int(y)))


def item_icon(k, size=16):
    return ITEM[k].resize((size * K, size * K), Image.NEAREST)


def crop(img, box):
    x, y, w, h = box
    return img.crop((x, y, x + w, y + h))


def bg(w, h):
    """흐린 마크 풍경 배경 (하늘 + 잔디 블록)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(70 + 60 * t), int(110 + 60 * t), int(170 + 40 * t)))
    for i in range(0, w, 32):
        hh = h - 120 + int(14 * np.sin(i / 70))
        d.rectangle([i, hh, i + 31, h], fill=(78, 58, 38))
        d.rectangle([i, hh, i + 31, hh + 8], fill=(88, 140, 56))
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 120))
    im.alpha_composite(ov)
    return im


# =====================================================================
def items_sheet():
    keys = list(ITEMS)
    cols, cell_w, cell_h = 4, 220, 210
    im = Image.new('RGBA', (cols * cell_w + 20, (len(keys) + cols - 1) // cols * cell_h + 70), (24, 22, 28, 255))
    text(im, (20, 18), 'WildRPG 1단계 아이템 텍스처 (32x32, 6배 확대)', (255, 230, 150))
    for i, k in enumerate(keys):
        x = 10 + (i % cols) * cell_w + 10
        y = 60 + (i // cols) * cell_h
        slot = Image.new('RGBA', (200, 200), (139, 139, 139, 255))
        dd = ImageDraw.Draw(slot)
        dd.rectangle([0, 0, 199, 199], outline=(55, 55, 55), width=4)
        dd.line([(4, 196), (196, 196)], fill=(255, 255, 255), width=4)
        dd.line([(196, 4), (196, 196)], fill=(255, 255, 255), width=4)
        im.alpha_composite(slot, (x, y))
        im.alpha_composite(ITEM[k].resize((192, 192), Image.NEAREST), (x + 4, y + 2))
        text(im, (x + 100, y + 176), NAMES[k], (255, 255, 255), center=True)
    # 실제 크기 줄
    return im


def hud_preview():
    W, H = 1100, 560
    im = bg(W, H)
    # HUD 카드
    card = big(hud_profile_card().img())
    paste(im, card, 20, 20)
    # 얼굴 (간단 모험가)
    face = Image.new('RGBA', (8, 8), (180, 120, 90, 255))
    fd = ImageDraw.Draw(face)
    fd.rectangle([0, 0, 7, 2], fill=(60, 40, 25)); fd.point([(1, 4), (5, 4)], fill=(255, 255, 255)); fd.point([(2, 4), (6, 4)], fill=(60, 70, 180))
    fd.rectangle([2, 6, 5, 6], fill=(110, 60, 40))
    paste(im, face.resize((44, 44), Image.NEAREST), 20 + 4 * K - 2, 20 + 4 * K - 2)
    xp = xp_bar_fill().img()
    paste(im, big(xp.crop((0, 0, 58, 4))), 20 + 30 * K, 20 + 18 * K)
    text(im, (20 + 32 * K, 20 + 3 * K), 'LV.14', (220, 255, 250))
    text(im, (20 + 62 * K, 20 + 3 * K - 1), '베테랑', (251, 191, 36))
    text(im, (20 + 122 * K, 20 + 14 * K), '64%', (200, 200, 210))
    # 코인 줄
    coin = coin_spin().img().crop((0, 0, 12, 12))
    band = Image.new('RGBA', (140 * K, 18 * K), (10, 10, 14, 150))
    paste(im, band, 20, 20 + 30 * K)
    paste(im, big(coin), 20 + 4 * K, 20 + 33 * K)
    text(im, (20 + 20 * K, 20 + 32 * K), '1,450', (255, 230, 120))
    text(im, (20 + 60 * K, 20 + 28 * K), '+25', (255, 200, 60))
    # 의뢰 트래커
    qp = quest_panel().img()
    panel = Image.new('RGBA', (140 * K, 14 * K))
    # 9-slice 펼치기 (간단 늘이기)
    qp_big = qp.resize((140, 14), Image.NEAREST)
    paste(im, big(qp_big), 20, 20 + 50 * K)
    paste(im, big(icon_pin().img()), 20 + 6 * K, 20 + 52 * K)
    text(im, (20 + 20 * K, 20 + 50 * K + 4), '스켈레톤 토벌  7 / 10', (230, 230, 230))
    # 회전 코인 8프레임
    text(im, (20, 250), '회전 금화 8프레임', (255, 230, 150))
    cs = coin_spin().img()
    for k in range(8):
        paste(im, up(cs.crop((0, k * 12, 12, k * 12 + 12)), 4), 20 + k * 56, 280)
    # 보스바
    bb = bossbar_themes().img()
    F = BOSSBAR['fills']
    y0 = 20
    names = [('moss', '고대 숲의 이끼 거신', 1.0), ('frost', '만년설의 서리 술사', 0.62), ('basalt', '현무암 용암 전갈', 0.4), ('end', '엔드 균열의 수호기사', 0.22)]
    for i, (t, nm, hp) in enumerate(names):
        x0 = 560
        y = y0 + i * 70
        text(im, (x0 + 200, y), nm, (255, 255, 255), center=True)
        frame = crop(bb, BOSSBAR['frames'][t])
        fr = big(frame)
        paste(im, fr, x0, y + 20)
        ox, oy = BOSSBAR['bar_offset'][t]
        fill = crop(bb, F[t]).crop((0, 0, int(182 * hp), 5))
        if t == 'end':
            delay = crop(bb, F['delay_white']).crop((0, 0, int(182 * (hp + 0.08)), 5))
            paste(im, big(delay), x0 + ox * K, y + 20 + oy * K)
        paste(im, big(fill), x0 + ox * K, y + 20 + oy * K)
        tick = crop(bb, BOSSBAR['phase_tick'])
        paste(im, big(tick), x0 + (ox + int(182 * 0.25) - 1) * K, y + 20 + (oy - 2) * K)
    # 공용 프레임 + 엠블럼
    y = y0 + 4 * 70
    text(im, (760, y), '진흙늪의 가마솥 마녀', (255, 255, 255), center=True)
    paste(im, big(crop(bb, BOSSBAR['frames']['common'])), 540, y + 20)
    em = boss_emblems().img().crop((0, 0, 16, 16))
    sx, sy, _, _ = BOSSBAR['emblem_socket_common']
    paste(im, big(em), 540 + sx * K, y + 20 + sy * K)
    ox, oy = BOSSBAR['bar_offset']['common']
    tint = crop(bb, F['common_tintable']).crop((0, 0, 120, 5))
    arr = np.array(tint).astype(float)
    arr[..., :3] *= np.array([0.55, 1.0, 0.35])
    paste(im, big(Image.fromarray(arr.astype(np.uint8))), 540 + ox * K, y + 20 + oy * K)
    # 쌍둥이
    y = y0 + 5 * 70 + 6
    text(im, (752, y), '성운과 일식의 쌍둥이', (255, 255, 255), center=True)
    paste(im, big(crop(bb, BOSSBAR['frames']['twin'])), 540, y + 20)
    lx, ly = BOSSBAR['bar_offset']['twin_left']
    rx, ry = BOSSBAR['bar_offset']['twin_right']
    paste(im, big(crop(bb, F['twin_nebula']).crop((0, 0, 70, 5))), 540 + lx * K, y + 20 + ly * K)
    paste(im, big(crop(bb, F['twin_eclipse']).crop((0, 0, 90, 5))), 540 + rx * K, y + 20 + ry * K)
    return im


def nine(img, w, h, b):
    """9-slice 늘이기 (가장자리 반복)."""
    sw, sh = img.size
    out = Image.new('RGBA', (w, h))
    cx = [(0, b, 0, b), (b, sw - b, b, w - b), (sw - b, sw, w - b, w)]
    cy = [(0, b, 0, b), (b, sh - b, b, h - b), (sh - b, sh, h - b, h)]
    for sx0, sx1, dx0, dx1 in cx:
        for sy0, sy1, dy0, dy1 in cy:
            part = img.crop((sx0, sy0, sx1, sy1))
            tw, th = sx1 - sx0, sy1 - sy0
            for yy in range(dy0, dy1, th):
                for xx in range(dx0, dx1, tw):
                    p = part.crop((0, 0, min(tw, dx1 - xx), min(th, dy1 - yy)))
                    out.alpha_composite(p, (xx, yy))
    return out


def tooltips_preview():
    W, H = 1100, 300
    im = bg(W, H)
    data = [('common', '대장장이 보호 주문서', '일반', ['강화 실패 시 단계 하락 방지']),
            ('rare', '장비 강화석', '희귀', ['강화 성공 확률 +10%']),
            ('epic', '공허 균열 낫', '영웅', ['공격력 +9', '공허 균열 베기']),
            ('legendary', '전설 장비 강화석', '전설', ['+8 이상 성공 확률 +20%'])]
    for i, (r, nm, tag, lines) in enumerate(data):
        x0, y0 = 20 + i * 270, 40
        w, h = 120, 34 + 10 * len(lines)
        bgimg = nine(tooltip_background(r).img(), w, h, RARITY[r]['border'])
        frimg = nine(tooltip_frame(r).img(), w, h, RARITY[r]['border'])
        bgimg.alpha_composite(frimg)
        paste(im, big(bgimg), x0, y0)
        col = RARITY[r]['main'][:3]
        text(im, (x0 + 22, y0 + 16), nm, col)
        chip = shop_widgets().img().crop(tuple(np.array(WIDGETS[f'rarity_{r}']) + [0, 0, WIDGETS[f'rarity_{r}'][0], WIDGETS[f'rarity_{r}'][1]]))
        chip = crop(shop_widgets().img(), WIDGETS[f'rarity_{r}'])
        paste(im, big(chip), x0 + 22, y0 + 38)
        text(im, (x0 + 22 + 26, y0 + 37), tag, (255, 255, 255), shadow=False)
        for j, ln in enumerate(lines):
            text(im, (x0 + 22, y0 + 62 + j * 20), ln, (200, 200, 210))
    text(im, (20, 10), '등급별 툴팁 (9-slice, 일반·희귀·영웅·전설)', (255, 230, 150))
    return im


def shop_preview():
    scr = shop_screen().img()
    wid = shop_widgets().img()
    region = crop(scr, SHOP['region'])
    W, H = 380 * K + 40, 260 * K + 20
    im = bg(W, H)
    ox, oy = 40, 10
    # 탭 (본체 왼쪽)
    tabs = ['deals', 'gear', 'boss', 'mount', 'relic']
    for i, t in enumerate(tabs):
        active = i == 2
        spr = crop(wid, WIDGETS['tab_active' if active else 'tab_inactive'])
        tx = SBX + SHOP['tabs_anchor'][0] - (3 if active else 0)
        ty = SBY + SHOP['tabs_anchor'][1] + i * SHOP['tab_step']
        paste(im, big(spr), ox + tx * K, oy + ty * K)
        io = WIDGETS['tab_icons_lit' if active else 'tab_icons_unlit']
        ic = wid.crop((io['origin'][0] + i * 16, io['origin'][1], io['origin'][0] + i * 16 + 16, io['origin'][1] + 16))
        paste(im, big(ic), ox + (tx + 7) * K, oy + (ty + 6) * K)
    paste(im, big(region), ox, oy)
    text(im, (ox + 180 * K, oy + 4), '떠돌이 상인의 목재 노점', (255, 236, 180), center=True)

    goods = [('moss_summon_stone', '이끼 거신', '300', 'normal'), ('frost_summon_stone', '서리 술사', '600', 'selected'),
             ('lava_summon_stone', '용암 전갈', '1,000', 'normal'), ('void_summon_stone', '수호기사', '1,500', 'locked'),
             ('enhancement_stone', '강화석', '120', 'deal'), ('legendary_enhancement_stone', '전설 강화석', '900', 'hover'),
             ('protection_scroll', '보호 주문서', '250', 'normal'), ('return_scroll', '귀환 두루마리', '60', 'normal'),
             ('soul_protection_vow', '영혼 서약', '400', 'normal'), ('ancient_relic_chest', '고대 유물함', '500', 'normal'),
             ('mount_token_dire_wolf', '흑철 늑대', '2,500', 'normal'), ('mount_token_cloud_sheep', '구름 양', '2,000', 'locked')]
    g = SHOP['grid']
    for i, (k, nm, price, st) in enumerate(goods):
        cx = SBX + g['origin'][0] + (i % 4) * (g['card'][0] + g['gap'])
        cy = SBY + g['origin'][1] + (i // 4) * (g['card'][1] + g['gap'])
        card = crop(wid, WIDGETS[f'card_{st}'])
        paste(im, big(card), ox + cx * K, oy + cy * K)
        icon = ITEM[k].resize((16, 16), Image.NEAREST)
        if st == 'locked':
            a = np.array(icon); a[..., :3] = (a[..., :3] * 0.12).astype(np.uint8); icon = Image.fromarray(a)
        paste(im, big(icon), ox + (cx + 16) * K, oy + (cy + 6) * K)
        if st == 'locked':
            paste(im, big(crop(wid, WIDGETS['lock_icon'])), ox + (cx + 18) * K, oy + (cy + 9) * K)
        text(im, (ox + (cx + 24) * K, oy + (cy + 27) * K), nm, (60, 36, 20) if st != 'locked' else (150, 140, 130), shadow=False, center=True)
        paste(im, big(crop(wid, WIDGETS['coin_7'])), ox + (cx + 9) * K, oy + (cy + 42) * K)
        text(im, (ox + (cx + 18) * K, oy + (cy + 40) * K), price, (255, 230, 140), shadow=False)
        if st == 'deal':
            paste(im, big(crop(wid, WIDGETS['deal_ribbon'])), ox + (cx - 2) * K, oy + (cy + 2) * K)
            text(im, (ox + (cx + 4) * K, oy + (cy + 1) * K), '-30%', (255, 255, 255), shadow=False)
    # 스크롤 손잡이
    tx, ty, _, _ = SHOP['scroll_track']
    paste(im, big(crop(wid, WIDGETS['scroll_thumb'])), ox + (SBX + tx) * K, oy + (SBY + ty + 2) * K)
    # 상세 패널
    ix, iy, _, _ = SHOP['detail_icon']
    paste(im, big(ITEM['frost_summon_stone']), ox + (SBX + ix + 4) * K, oy + (SBY + iy + 4) * K)
    dx = SBX + SHOP['detail_panel'][0]
    dy = SBY + SHOP['detail_panel'][1]
    text(im, (ox + (dx + 45) * K, oy + (dy + 50) * K), '서리 술사 소환석', (60, 36, 20), shadow=False, center=True)
    paste(im, big(crop(wid, WIDGETS['rarity_epic'])), ox + (dx + 32) * K, oy + (dy + 64) * K)
    text(im, (ox + (dx + 45) * K, oy + (dy + 63) * K), '영웅', (255, 255, 255), shadow=False, center=True)
    for j, ln in enumerate(['눈 덮인 산에서', '만년설의 서리 술사를', '소환합니다.']):
        text(im, (ox + (dx + 6) * K, oy + (dy + 72 + j * 9) * K), ln, (70, 46, 26), shadow=False)
    for j, lab in enumerate(['-1', '+1', '+16', 'MAX']):
        bx = dx + 4 + j * 21
        by = dy + 106
        paste(im, big(crop(wid, WIDGETS['qty_normal'])), ox + bx * K, oy + by * K)
        text(im, (ox + (bx + 10) * K, oy + (by + 3) * K - 2), lab, (255, 240, 210), center=True)
    tx, ty, tw, th = SHOP['detail_total']
    paste(im, big(crop(wid, WIDGETS['coin_7'])), ox + (SBX + tx + 3) * K, oy + (SBY + ty + 2) * K)
    text(im, (ox + (SBX + tx + 13) * K, oy + (SBY + ty) * K + 2), '600 x1', (70, 46, 26), shadow=False)
    paste(im, big(crop(wid, WIDGETS['buy_normal'])), ox + (dx + 3) * K, oy + (dy + 138) * K)
    text(im, (ox + (dx + 45) * K, oy + (dy + 141) * K), '구매하기', (255, 255, 255), center=True)
    # 상태 바
    sx, sy, _, _ = SHOP['status_bar']
    paste(im, big(crop(wid, WIDGETS['coin_9'])), ox + (SBX + sx + 6) * K, oy + (SBY + sy + 4) * K)
    text(im, (ox + (SBX + sx + 18) * K, oy + (SBY + sy + 3) * K), '1,450', (255, 230, 120))
    text(im, (ox + (SBX + 282) * K, oy + (SBY + sy + 3) * K), '빠른 판매함', (230, 210, 170), center=False) if False else None
    text(im, (ox + (SBX + 236) * K, oy + (SBY + sy + 3) * K), '빠른 판매', (230, 210, 170))
    return im


def forge_preview():
    scr = forge_screen().img()
    reg = crop(scr, FORGE['region'])
    W, H = 360 * K + 20, 260 * K
    im = bg(W, H)
    ox, oy = 10, 0
    paste(im, big(reg), ox, oy)
    tx, ty, tw, th = FORGE['title_plaque']
    text(im, (ox + (tx + tw / 2) * K, oy + (ty + 2) * K), '심층암 & 용암 대장간', (255, 200, 150), center=True)

    def R_(x, y):
        return ox + (FBX + x) * K, oy + (FBY + y) * K
    x, y, w, h = FORGE['big_slot']
    paste(im, big(ITEM['void_rift_scythe']), *R_(x + 4, y + 4))
    text(im, R_(x + 26, y + 26), '+7', (255, 230, 120))
    for (x, y, w, h), k in zip(FORGE['support_slots'], ['enhancement_stone', 'protection_scroll']):
        paste(im, big(ITEM[k].resize((16, 16), Image.NEAREST)), *R_(x + 3, y + 3))
    x, y, w, h = FORGE['stat_box']
    text(im, R_(x + 6, y + 3), '공허 균열 낫  +7 → +8', (230, 220, 255))
    text(im, R_(x + 6, y + 18), '공격력 12.0 → 13.5', (210, 210, 220))
    text(im, R_(x + 92, y + 18), '(+1.5)', (90, 230, 110))
    text(im, R_(x + 6, y + 31), '치명타 5% → 6%', (210, 210, 220))
    x, y, w, h = FORGE['prob_bar']
    ex = FORGE['extras']
    segs = [('prob_success', 0.55), ('prob_keep', 0.3), ('prob_down', 0.15)]
    cur = x + 1
    for key, frac in segs:
        ww = int((w - 2) * frac)
        tile = crop(scr, ex[key])
        strip = tile.resize((ww, 8), Image.NEAREST)
        paste(im, big(strip), *R_(cur, y + 1))
        cur += ww
    text(im, R_(x, y - 11), '성공 55%  유지 30%  하락 15%', (220, 220, 220))
    paste(im, big(crop(scr, ex['warn_icon'])), *R_(x, y + 12))
    text(im, R_(x + 12, y + 11), '+7 이상: 하락 주의', (255, 200, 90))
    x, y, w, h = FORGE['cost_box']
    text(im, R_(x + 6, y + 6), '비용 800', (255, 230, 120))
    text(im, R_(x + 66, y + 6), '보유 1,450', (200, 200, 210))
    x, y, w, h = FORGE['forge_button']
    paste(im, big(crop(scr, ex['button_normal'])), *R_(x, y))
    text(im, R_(x + w / 2 + 6, y + 8), '단조하기', (255, 240, 220), center=True)
    # 망치 3프레임 표시
    hx_, hy_ = ex['hammer_frames']['origin']
    for k in range(3):
        paste(im, big(scr.crop((hx_ + k * 32, hy_, hx_ + k * 32 + 32, hy_ + 32))), ox + (340 + 0) * K - 20, oy + (120 + k * 34) * K - 80) if False else None
    return im


def wardrobe_preview():
    scr = wardrobe_screen().img()
    reg = crop(scr, WARDROBE['region'])
    W, H = 412 * K + 60, 258 * K
    im = bg(W, H)
    ox, oy = 50, 0
    ex = WARDROBE['extras']
    paste(im, big(reg), ox, oy)
    for i in range(5):
        active = i == 0
        spr = crop(scr, ex['tab_active' if active else 'tab_inactive'])
        tx = WBX + WARDROBE['tabs_anchor'][0] - (4 if active else 0)
        ty = WBY + WARDROBE['tabs_anchor'][1] + i * WARDROBE['tab_step']
        paste(im, big(spr), ox + tx * K, oy + ty * K)
        io = ex['tab_icons_lit' if active else 'tab_icons_unlit']
        ic = scr.crop((io['origin'][0] + i * 16, io['origin'][1], io['origin'][0] + i * 16 + 16, io['origin'][1] + 16))
        paste(im, big(ic), ox + (tx + 8) * K, oy + (ty + 6) * K)

    def R_(x, y):
        return ox + (WBX + x) * K, oy + (WBY + y) * K
    # 플레이어 실루엣 (복셀 캐릭터 대충)
    vx, vy, vw, vh = WARDROBE['viewport']
    body = Image.new('RGBA', (24, 60))
    d = ImageDraw.Draw(body)
    d.rectangle([6, 0, 17, 11], fill=(196, 140, 100)); d.rectangle([6, 0, 17, 3], fill=(70, 46, 30))
    d.point([(8, 6), (14, 6)], fill=(40, 60, 160))
    d.rectangle([6, 12, 17, 29], fill=(40, 120, 140)); d.rectangle([2, 12, 5, 29], fill=(196, 140, 100)); d.rectangle([18, 12, 21, 29], fill=(196, 140, 100))
    d.rectangle([6, 30, 11, 47], fill=(50, 50, 110)); d.rectangle([12, 30, 17, 47], fill=(44, 44, 100))
    # 왕관
    d.polygon([(6, 0), (6, -4), (9, -1), (12, -5), (15, -1), (17, -4), (17, 0)], fill=(240, 190, 50))
    paste(im, big(body.resize((48, 120), Image.NEAREST)), *R_(vx + vw / 2 - 24, vy + vh - 150))
    # 날개 (뒤) 표현은 생략
    po = ex['part_icons']['origin']
    for i, p in enumerate(PARTS):
        x, y, w, h = WARDROBE['part_slots'][p]
        if p == 'head':
            paste(im, big(ITEM['sculk_eclipse_crown'].resize((16, 16), Image.NEAREST)), *R_(x + 5, y + 5))
            paste(im, big(crop(scr, ex['slot_selected'])), *R_(x, y))
        elif p == 'weapon':
            paste(im, big(ITEM['void_rift_scythe'].resize((16, 16), Image.NEAREST)), *R_(x + 5, y + 5))
        else:
            ic = scr.crop((po[0] + (i % 4) * 16, po[1] + (i // 4) * 16, po[0] + (i % 4) * 16 + 16, po[1] + (i // 4) * 16 + 16))
            paste(im, big(ic), *R_(x + 5, y + 5))
    x, y, w, h = WARDROBE['collection_panel']
    text(im, R_(x + w / 2, y + 2), '보유 도감  21 / 48', (255, 230, 200), center=True)
    for j, (nm, col) in enumerate([('스컬크 일식 왕관', (170, 90, 230)), ('공허 균열 낫', (170, 90, 230)), ('홍염룡의 날개', (230, 160, 30)),
                                     ('고양이 귀', (40, 140, 200)), ('꽃잎 발자국', (90, 100, 110))]):
        text(im, R_(x + 8, y + 19 + j * 13), nm, col, shadow=False)
    text(im, R_(x + 8, y + 126), '공허 세트  2 / 4', (80, 50, 40), shadow=False)
    fill = crop(scr, ex['set_bar_fill']).resize((58, 6), Image.NEAREST)
    sx, sy, _, _ = WARDROBE['set_bar']
    paste(im, big(fill), *R_(sx, sy))
    for (tx, ty, _, _), on, lab in zip(WARDROBE['toggles'], [True, False], ['갑옷 숨기기', '겉날개 대체']):
        paste(im, big(crop(scr, ex['toggle_on' if on else 'toggle_off'])), *R_(tx, ty))
        text(im, R_(tx + 28, ty + 1), lab, (80, 50, 40), shadow=False)
    paste(im, big(crop(scr, ex['rotate_left'])), *R_(vx + 34, vy + vh - 8))
    paste(im, big(crop(scr, ex['rotate_right'])), *R_(vx + 58, vy + vh - 8))
    return im


def codex_preview():
    sk = skill_tree_codex().img()
    W, H = 410 * K, 250 * K
    im = bg(W, H)
    ox, oy = 10, 4
    paste(im, big(crop(sk, SKILL['region'])), ox, oy)
    ex = SKILL['extras']
    names = {'warrior': '전사', 'hunter': '사냥꾼', 'miner': '광부', 'explorer': '탐험가'}
    for li, (lane, cx) in enumerate(SKILL['lane_centers_x'].items()):
        text(im, (ox + cx * K, oy + 48 * K), names[lane], (70, 40, 20), shadow=False, center=True)
        states = ['learned', 'learned', 'available', 'locked', 'locked'] if li != 1 else ['learned', 'available', 'locked', 'locked', 'locked']
        for k, st in enumerate(states):
            ny = 72 + k * 32
            if k:
                link = crop(sk, ex['link_v_on' if states[k - 1] == 'learned' and st != 'locked' else 'link_v_off'])
                paste(im, big(link.resize((3, 10), Image.NEAREST)), ox + (cx - 1) * K, oy + (ny - 10) * K)
            if k == 4:
                n = crop(sk, ex['node_ultimate'])
                paste(im, big(n), ox + (cx - 13) * K, oy + (ny - 2) * K)
            else:
                n = crop(sk, ex[f'node_{st}'])
                paste(im, big(n), ox + (cx - 11) * K, oy + ny * K)
            emb = sk.crop((ex['lane_emblems']['origin'][0] + li * 16, ex['lane_emblems']['origin'][1], ex['lane_emblems']['origin'][0] + li * 16 + 16, ex['lane_emblems']['origin'][1] + 16))
            if st != 'locked':
                small = emb.resize((10, 10), Image.NEAREST)
                paste(im, big(small), ox + (cx - 5) * K, oy + (ny + 6 + (1 if k == 4 else 0)) * K)
    text(im, (ox + 200 * K, oy + 220 * K), '남은 스킬 포인트 3', (60, 40, 20), shadow=False, center=True)
    return im


def board_preview():
    qb = daily_quest_board().img()
    bt = boss_bestiary_tome().img()
    W, H = (320 + 370) * K + 30, 225 * K
    im = bg(W, H)
    ox, oy = 10, 10
    paste(im, big(qb), ox, oy)
    text(im, (ox + 160 * K, oy + 7 * K), '매일 의뢰 게시판', (255, 230, 180), center=True)
    quests = [('스켈레톤 토벌', ['스켈레톤 10마리', '처치하기'], 0.7, '35'), ('밀 납품', ['밀 64개를', '납품하기'], 1.0, '30'), ('공허의 방랑자', ['엔더맨 4마리', '처치하기'], 0.25, '60')]
    for (nx, ny, nw, nh), (t, body, prog, rw) in zip(QUEST['notes'], quests):
        text(im, (ox + (nx + nw / 2) * K, oy + (ny + 13) * K), t, (70, 40, 20), shadow=False, center=True)
        for j, ln in enumerate(body):
            text(im, (ox + (nx + 8) * K, oy + (ny + 31 + j * 13) * K), ln, (90, 60, 35), shadow=False)
        fill = xp_bar_fill().img().crop((0, 0, int(68 * prog), 4)).resize((int(68 * prog), 6), Image.NEAREST)
        paste(im, big(fill), ox + (nx + 9) * K, oy + (ny + 93) * K)
        text(im, (ox + (nx + nw / 2) * K, oy + (ny + 107) * K), f'보상 {rw} 코인', (255, 230, 140), center=True)
        if prog >= 1:
            paste(im, big(icon_check().img()), ox + (nx + nw - 16) * K, oy + (ny + 12) * K)
    x, y, w, h = QUEST['reroll_box']
    text(im, (ox + (x + 16) * K, oy + (y + 3) * K), '다시 뽑기 15', (255, 230, 140))
    bx = ox + 320 * K + 20
    paste(im, big(bt), bx, oy)
    x, y, w, h = BESTIARY['portrait']
    em = boss_emblems().img().crop((16 * 3, 16, 16 * 4, 32))
    paste(im, up(em, 12), bx + (x + 4) * K, oy + (y + 4) * K)
    x, y, w, h = BESTIARY['name_plate']
    text(im, (bx + (x + w / 2) * K, oy + (y + 1) * K), '엔드 균열의 수호기사', (230, 200, 255), center=True)
    x, y, w, h = BESTIARY['subtitle']
    text(im, (bx + (x + w / 2) * K, oy + (y - 1) * K), '메인 보스 4 · 엔드 외곽 섬', (90, 60, 35), shadow=False, center=True)
    o = BESTIARY['right_lines']
    for j, ln in enumerate(['체력 600 · 방어 14', '검기 발사', '중력 반전', '체력 25% 각성 변신', '처치 1회 · 최단 3:41']):
        text(im, (bx + (o['origin'][0] + 6) * K, oy + (o['origin'][1] + j * o['step'] - 11) * K), ln, (70, 40, 20), shadow=False)
    x, y, w, h = BESTIARY['reward_box']
    text(im, (bx + (x + 6) * K, oy + (y + 4) * K), '보상: 1,000 코인', (90, 50, 20), shadow=False)
    text(im, (bx + (x + 6) * K, oy + (y + 20) * K), '전설 무기 1종 선택', (150, 90, 10), shadow=False)
    return im


def gate_preview():
    g = dungeon_gate_entry().img()
    im = bg(240 * K, 230 * K)
    paste(im, big(g), 20, 10)
    text(im, (20 + 110 * K, 10 + 192 * K), '심층 균열 던전', (220, 230, 240), center=True)
    return im


def main(out):
    os.makedirs(out, exist_ok=True)
    for name, fn in [('1_items', items_sheet), ('2_hud_bossbar', hud_preview), ('3_tooltips', tooltips_preview),
                     ('4_shop', shop_preview), ('5_forge', forge_preview), ('6_wardrobe', wardrobe_preview),
                     ('7_skill_tree', codex_preview), ('8_quest_bestiary', board_preview), ('9_dungeon_gate', gate_preview)]:
        fn().convert('RGB').save(os.path.join(out, name + '.png'), optimize=True)
        print(name)


if __name__ == '__main__':
    main(sys.argv[1])
