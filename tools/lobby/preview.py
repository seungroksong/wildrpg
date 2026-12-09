"""로비 마을 미리보기 그림 (등각 투영 + 위에서 본 지도). build_lobby.py 가 불러 씁니다."""
from __future__ import annotations

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

COLORS = {
    "grass_block": ((104, 160, 64), (121, 85, 58)),
    "dirt": (134, 96, 67), "coarse_dirt": (119, 85, 59), "dirt_path": (148, 122, 65), "gravel": (131, 127, 126),
    "stone": (125, 125, 125), "andesite": (136, 136, 137), "cobblestone": (112, 112, 112), "mossy_cobblestone": (100, 118, 92),
    "tuff": (108, 109, 102),
    "stone_bricks": (122, 121, 122), "mossy_stone_bricks": (115, 121, 105), "chiseled_stone_bricks": (119, 118, 119),
    "polished_andesite": (132, 135, 134), "smooth_stone": (158, 158, 158), "prismarine_bricks": (99, 171, 158),
    "water": (63, 118, 228), "sea_lantern": (172, 199, 190), "stone_brick_stairs": (122, 121, 122),
    "spruce_planks": (114, 84, 48), "spruce_stairs": (114, 84, 48), "spruce_slab": (114, 84, 48), "spruce_fence": (114, 84, 48),
    "spruce_log": (58, 37, 16), "stripped_spruce_log": (115, 89, 52), "dark_oak_log": (60, 46, 26),
    "dark_oak_planks": (66, 43, 20), "dark_oak_stairs": (66, 43, 20),
    "red_wool": (161, 39, 34), "white_wool": (233, 236, 236), "white_terracotta": (209, 178, 161),
    "cobbled_deepslate": (77, 77, 80), "polished_deepslate": (72, 72, 73), "polished_deepslate_slab": (72, 72, 73),
    "deepslate_tiles": (54, 54, 55), "deepslate_tile_stairs": (54, 54, 55), "bricks": (150, 97, 83),
    "lava_cauldron": (207, 92, 20), "magma_block": (142, 63, 31), "blast_furnace": (80, 80, 81), "campfire": (230, 150, 40),
    "anvil": (68, 68, 68), "smithing_table": (57, 58, 70), "grindstone": (142, 142, 142), "cauldron": (74, 73, 74),
    "barrel": (134, 100, 58), "chest": (162, 116, 46), "hay_block": (166, 136, 38), "composter": (112, 70, 35),
    "glass": (190, 220, 230), "bookshelf": (117, 94, 59), "lectern": (173, 137, 83),
    "polished_blackstone_bricks": (48, 42, 49), "chiseled_polished_blackstone": (53, 48, 56), "polished_blackstone_stairs": (48, 42, 49),
    "crying_obsidian": (60, 20, 110), "amethyst_block": (133, 97, 191), "amethyst_cluster": (163, 126, 207),
    "oak_log": (109, 85, 50), "oak_leaves": (60, 120, 40), "flowering_azalea_leaves": (100, 130, 70),
    "cherry_log": (54, 33, 44), "cherry_leaves": (229, 172, 194), "spruce_leaves": (46, 80, 46),
    "lantern": (250, 200, 90), "soul_lantern": (90, 220, 230), "scaffolding": (170, 132, 73),
    "wildrpg:market_stall": (200, 60, 60), "wildrpg:quest_board": (210, 170, 60), "wildrpg:forge_anvil": (90, 160, 230),
    "poppy": (200, 30, 30), "dandelion": (240, 220, 40), "cornflower": (70, 100, 220), "oxeye_daisy": (240, 240, 230),
    "allium": (180, 110, 220), "azure_bluet": (220, 230, 240), "short_grass": (90, 150, 60),
    "polished_diorite": (192, 193, 194), "calcite": (223, 224, 220), "quartz_pillar": (235, 230, 222),
    "smooth_quartz": (236, 230, 223), "quartz_stairs": (236, 230, 223), "chiseled_quartz_block": (231, 226, 218),
    "gold_block": (246, 208, 62), "raw_gold_block": (221, 169, 47), "iron_block": (220, 220, 220), "iron_bars": (140, 140, 140),
    "lightning_rod": (200, 110, 80), "chiseled_tuff_bricks": (99, 103, 95),
    "cherry_planks": (226, 178, 172), "stripped_cherry_wood": (215, 145, 148), "stripped_cherry_log": (215, 145, 148),
    "cherry_stairs": (226, 178, 172), "cherry_slab": (226, 178, 172), "pink_stained_glass": (240, 170, 200),
    "pink_wool": (237, 141, 172), "flowering_azalea": (100, 140, 60),
    "deepslate_bricks": (70, 70, 71), "cracked_deepslate_bricks": (64, 64, 65), "chiseled_deepslate": (54, 54, 54),
    "deepslate_brick_stairs": (70, 70, 71), "soul_campfire": (80, 220, 230), "soul_soil": (75, 57, 46),
    "chain": (60, 64, 75), "skeleton_skull": (200, 200, 200),
    "wildrpg:bank_vault": (250, 210, 70), "wildrpg:wardrobe_mirror": (230, 120, 220), "wildrpg:dungeon_gate": (140, 60, 220),
}
THIN = ("fence", "lantern", "potted", "cluster", "poppy", "dandelion", "cornflower", "daisy", "allium", "bluet", "short_grass", "campfire")
HALF = ("_slab", "lectern", "cauldron", "composter", "grindstone")


def color(name):
    short = name.replace("minecraft:", "")
    c = COLORS.get(short) or COLORS.get(name)
    if c is None:
        h = hashlib.md5(short.encode()).digest()
        c = (h[0] // 2 + 60, h[1] // 2 + 60, h[2] // 2 + 60)
    return c


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def render_iso(blocks, size, height, rot, path, w=14):
    """rot: 0 = 남동쪽에서, 1 = 남서쪽에서, 2 = 북서쪽에서 본 모습."""
    def tr(x, z):
        for _ in range(rot):
            x, z = z, size - 1 - x
        return x, z

    pts = {}
    for (x, y, z), (n, p) in blocks.items():
        pts[(*tr(x, z), y)] = n
    hw, hh, vh = w / 2, w / 4, w * 0.6
    W = int(size * w + 40)
    H = int(size * hh * 2 + height * vh + 60)
    img = Image.new("RGB", (W, H), (150, 190, 235))
    # 하늘 그라데이션
    d = ImageDraw.Draw(img)
    for yy in range(H):
        t = yy / H
        d.line([(0, yy), (W, yy)], fill=(int(120 + 80 * t), int(170 + 50 * t), int(235 - 10 * t)))
    ox, oy = W / 2, height * vh + 20

    def solid(x, z, y):
        n = pts.get((x, z, y))
        return n is not None and not any(k in n for k in THIN + HALF) and "glass" not in n and "water" not in n and "leaves" not in n

    for (x, z, y) in sorted(pts, key=lambda k: (k[0] + k[1], k[2], k[0])):
        n = pts[(x, z, y)]
        short = n.replace("minecraft:", "")
        c = color(n)
        top_c = c[0] if isinstance(c[0], tuple) else c
        side_c = c[1] if isinstance(c[0], tuple) else c
        sx = ox + (x - z) * hw
        sy = oy + (x + z) * hh - y * vh
        s, hgt = 1.0, 1.0
        if any(k in short for k in THIN):
            s, hgt = 0.35, 0.9 if "lantern" not in short else 0.5
        elif any(k in short for k in HALF):
            hgt = 0.6
        top_y = sy - vh * (hgt - 1)
        cx = sx
        a = hw * s
        b = hh * s
        top = [(cx, top_y - b), (cx + a, top_y), (cx, top_y + b), (cx - a, top_y)]
        left = [(cx - a, top_y), (cx, top_y + b), (cx, sy + b + vh * 0 + vh * 0 + vh), (cx - a, sy + vh)]
        right = [(cx + a, top_y), (cx, top_y + b), (cx, sy + b + vh), (cx + a, sy + vh)]
        if s < 1:
            left = [(cx - a, top_y), (cx, top_y + b), (cx, sy + vh + b), (cx - a, sy + vh)]
            right = [(cx + a, top_y), (cx, top_y + b), (cx, sy + vh + b), (cx + a, sy + vh)]
        glow = short in ("lantern", "soul_lantern", "sea_lantern", "campfire", "lava_cauldron")
        if not solid(x, z + 1, y) or s < 1:
            d.polygon(left, fill=shade(side_c, 0.72 if not glow else 1.0))
        if not solid(x + 1, z, y) or s < 1:
            d.polygon(right, fill=shade(side_c, 0.86 if not glow else 1.0))
        if not solid(x, z, y + 1) or hgt < 1:
            d.polygon(top, fill=shade(top_c, 1.0 if not glow else 1.15))
            if s == 1 and hgt == 1 and short not in ("water", "glass"):
                d.line([top[0], top[1], top[2], top[3], top[0]], fill=shade(top_c, 0.88), width=1)
    img = img.crop(img.getbbox())
    img.save(path)


def render_map(blocks, size, path, labels, cell=14):
    top = {}
    for (x, y, z), (n, _) in blocks.items():
        if (x, z) not in top or y > top[(x, z)][0]:
            top[(x, z)] = (y, n)
    img = Image.new("RGB", (size * cell, size * cell), (40, 50, 70))
    d = ImageDraw.Draw(img)
    for (x, z), (y, n) in top.items():
        c = color(n)
        c = c[0] if isinstance(c[0], tuple) else c
        f = 0.75 + 0.25 * min(1.0, (y - 10) / 20)
        d.rectangle([x * cell, z * cell, x * cell + cell - 1, z * cell + cell - 1], fill=shade(c, f))
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for text, x, z in labels:
        tx, ty = x * cell, z * cell
        bb = d.textbbox((tx, ty), text, font=font, anchor="mm")
        d.rectangle([bb[0] - 5, bb[1] - 3, bb[2] + 5, bb[3] + 3], fill=(20, 20, 30))
        d.text((tx, ty), text, font=font, fill=(255, 235, 150), anchor="mm")
    img.save(path)


def render(blocks, size, height, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    c = size // 2
    render_iso(blocks, size, height, 0, os.path.join(out_dir, "preview_se.png"))
    render_iso(blocks, size, height, 2, os.path.join(out_dir, "preview_nw.png"))
    labels = [("SPAWN / FOUNTAIN", c, c + 5), ("SHOP", c + 17, c), ("FORGE", c - 17, c), ("GUILD (QUESTS)", c, c + 17),
              ("RETURN GATE", c, c - 27), ("BANK", c + 13, c - 14), ("WARDROBE", c - 13, c + 14),
              ("DUNGEON", c + 13, c + 14)]
    render_map(blocks, size, os.path.join(out_dir, "map_top.png"), labels)
    print("preview ->", out_dir)
