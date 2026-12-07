"""모든 1단계 아트를 만들어 src/main/resources/assets/wildrpg/textures 에 쓴다.

사용: python3 design/pixel-source/build.py   (저장소 루트에서)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from items import ITEMS, mod_icon
from gui_hud import *
from gui_shop import shop_screen, shop_widgets, tab_icon, SHOP, WIDGETS
from gui_forge import forge_screen, FORGE
from gui_wardrobe import wardrobe_screen, WARDROBE
from gui_codex import skill_tree_codex, daily_quest_board, boss_bestiary_tome, dungeon_gate_entry, SKILL, QUEST, BESTIARY, GATE
from gui_boss import bossbar_themes, boss_emblems, BOSSBAR, EMBLEMS

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'wildrpg')
TEX = os.path.join(ASSETS, 'textures')


def save(cv, rel, size=None):
    p = os.path.join(TEX, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img = cv.img()
    if size:
        from PIL import Image
        full = Image.new('RGBA', size, (0, 0, 0, 0))
        full.alpha_composite(img, (0, 0))
        img = full
    img.save(p, optimize=True)
    return p


def nine_slice_meta(path, w, h, b):
    with open(path + '.mcmeta', 'w') as f:
        json.dump({'gui': {'scaling': {'type': 'nine_slice', 'width': w, 'height': h, 'border': b}}}, f, indent=2)
        f.write('\n')


def main():
    for k, fn in ITEMS.items():
        save(fn(), f'item/{k}.png')
    mod_icon().img().save(os.path.join(ASSETS, 'icon.png'), optimize=True)

    save(hud_profile_card(), 'gui/hud/hud_profile_card.png')
    save(coin_spin(), 'gui/hud/coin_spin.png')
    p = save(quest_panel(), 'gui/sprites/hud/quest_panel.png'); nine_slice_meta(p, 32, 32, 4)
    save(icon_check(), 'gui/sprites/hud/quest_check.png')
    save(icon_pin(), 'gui/sprites/hud/quest_pin.png')
    save(xp_bar_fill(), 'gui/sprites/hud/xp_bar_fill.png')
    for r in ('common', 'rare', 'epic', 'legendary'):
        b = RARITY[r]['border']
        p = save(tooltip_background(r), f'gui/sprites/tooltip/{r}_background.png'); nine_slice_meta(p, 32, 32, b)
        p = save(tooltip_frame(r), f'gui/sprites/tooltip/{r}_frame.png'); nine_slice_meta(p, 32, 32, b)

    save(shop_screen(), 'gui/shop/shop_stall_screen.png')
    save(shop_widgets(), 'gui/shop/shop_widgets.png')
    for k in ('deals', 'gear', 'boss', 'mount', 'relic'):
        save(tab_icon(k, True), f'gui/shop/tab_{k}.png')
    save(forge_screen(), 'gui/forge/forge_deepslate_screen.png')
    save(wardrobe_screen(), 'gui/wardrobe/wardrobe_velvet_screen.png')
    save(skill_tree_codex(), 'gui/codex/skill_tree_codex.png')
    save(daily_quest_board(), 'gui/codex/daily_quest_board.png')
    save(boss_bestiary_tome(), 'gui/codex/boss_bestiary_tome.png')
    save(dungeon_gate_entry(), 'gui/codex/dungeon_gate_entry.png')
    save(bossbar_themes(), 'gui/bossbar/bossbar_themes.png')
    save(boss_emblems(), 'gui/bossbar/boss_emblems.png')

    layout = {
        '_note': '모든 좌표는 [x, y, w, h] 픽셀. screen의 body 안쪽 좌표는 body 왼쪽 위 기준(rel), region/extras/atlas 좌표는 텍스처 기준.',
        'hud_profile_card': {'size': [140, 28], 'face_slot': [3, 3, 22, 22], 'face_frame_tint': [1, 1, 26, 26],
                             'level_badge': [30, 3, 27, 11], 'title_text': [60, 4, 76, 9], 'xp_track': [30, 17, 90, 6],
                             'xp_fill_sprite': 'wildrpg:hud/xp_bar_fill', 'xp_fill_offset': [30, 18], 'percent_text': [122, 16]},
        'coin_spin': {'frame': [12, 12], 'frames': 8, 'frametime': 3},
        'hud_quest_panel': {'sprite': 'wildrpg:hud/quest_panel', 'border': 4, 'icons': ['wildrpg:hud/quest_check', 'wildrpg:hud/quest_pin'], 'icon_size': 9},
        'shop_stall_screen': SHOP, 'shop_widgets': WIDGETS,
        'forge_deepslate_screen': FORGE, 'wardrobe_velvet_screen': WARDROBE,
        'skill_tree_codex': SKILL, 'daily_quest_board': QUEST, 'boss_bestiary_tome': BESTIARY, 'dungeon_gate_entry': GATE,
        'bossbar_themes': BOSSBAR, 'boss_emblems': EMBLEMS,
        'tooltip': {r: {'background': f'wildrpg:tooltip/{r}_background', 'frame': f'wildrpg:tooltip/{r}_frame', 'border': RARITY[r]['border']} for r in RARITY},
    }
    with open(os.path.join(TEX, 'gui', 'GUI_LAYOUT.json'), 'w') as f:
        json.dump(layout, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('done')


if __name__ == '__main__':
    main()
