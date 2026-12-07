"""로비 마을(공중섬) 설계도.

이 파일 하나가 로비 마을의 원본입니다. 실행하면 두 가지가 만들어집니다.
  1) src/main/resources/data/wildrpg/structure/lobby_town.nbt  (모드가 로비 차원에 설치하는 구조물)
  2) design/lobby/preview_*.png                                   (미리보기 그림)

실행:  python tools/lobby/build_lobby.py      (Pillow 필요: pip install pillow)

좌표: x = 동(+), z = 남(+), y = 위(+). 섬 중심은 (C, TOP, C).
모드 쪽에서는 구조물의 (C, TOP+1, C) 가 로비 차원의 (0, 65, 0) 에 오도록 놓습니다 (LobbyManager.java).
건물 위치를 바꾸면 LobbyManager 의 GATE_* 좌표(귀환 게이트)도 같이 확인하세요.
"""
from __future__ import annotations

import gzip
import math
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

SIZE = 63          # 가로·세로
C = SIZE // 2      # 중심 (31)
TOP = 16           # 섬 윗면 y (구조물 안 좌표)
HEIGHT = 44        # 구조물 높이
R = 29             # 섬 반지름

# 구조물 파일의 DataVersion. 일부러 예전 값(1.21.4)을 넣습니다.
# 게임이 불러올 때 자동으로 최신 형식으로 올려 주므로 26.x 에서도 그대로 동작합니다.
DATA_VERSION = 4189

rnd = random.Random(20261207)
blocks: dict[tuple[int, int, int], tuple[str, dict]] = {}


def put(x, y, z, name, **props):
    if 0 <= x < SIZE and 0 <= y < HEIGHT and 0 <= z < SIZE:
        if name == "air":
            blocks.pop((x, y, z), None)
        else:
            blocks[(x, y, z)] = ("minecraft:" + name if ":" not in name else name, {k: str(v).lower() for k, v in props.items()})


def fill(x1, y1, z1, x2, y2, z2, name, **props):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                put(x, y, z, name, **props)


def get(x, y, z):
    b = blocks.get((x, y, z))
    return b[0] if b else None


# ---------------------------------------------------------------- 섬

def island():
    for x in range(SIZE):
        for z in range(SIZE):
            d = math.hypot(x - C, z - C)
            edge = R + 1.2 * math.sin(math.atan2(z - C, x - C) * 5) + 0.8 * math.sin(math.atan2(z - C, x - C) * 11)
            if d > edge:
                continue
            t = d / edge
            depth = int(3 + (1 - t * t) * 13 + rnd.random() * 2.5)
            for k in range(depth):
                y = TOP - k
                if k == 0:
                    name = "grass_block"
                elif k < 3:
                    name = "dirt" if rnd.random() > 0.15 else "coarse_dirt"
                else:
                    r = rnd.random()
                    name = "stone" if r < 0.55 else "andesite" if r < 0.75 else "cobblestone" if r < 0.88 else "mossy_cobblestone"
                    if k == depth - 1 and rnd.random() < 0.3:
                        name = "tuff"
                put(x, y, z, name, **({"snowy": False} if name == "grass_block" else {}))
            # 가장자리 산울타리 (길 자리는 비움)
            if edge - 1.6 < d <= edge and not on_road(x, z):
                put(x, TOP + 1, z, "oak_leaves" if rnd.random() < 0.8 else "flowering_azalea_leaves",
                    persistent=True, distance=1, waterlogged=False)


def on_road(x, z):
    return abs(x - C) <= 1 or abs(z - C) <= 1


# ---------------------------------------------------------------- 광장 / 길

def plaza():
    for x in range(SIZE):
        for z in range(SIZE):
            d = math.hypot(x - C, z - C)
            if d <= 8.5:
                if d <= 3.5:
                    name = "chiseled_stone_bricks" if (x + z) % 2 == 0 else "polished_andesite"
                elif d > 7.5:
                    name = "stone_bricks"
                else:
                    name = "polished_andesite" if (int(d * 2) % 3) else "smooth_stone"
                put(x, TOP, z, name)
            elif on_road(x, z) and d <= R - 2:
                r = rnd.random()
                put(x, TOP, z, "dirt_path" if r < 0.6 else "gravel" if r < 0.8 else "cobblestone")
    # 분수대: 5x5 수반 + 가운데 기둥
    fill(C - 2, TOP + 1, C - 2, C + 2, TOP + 1, C + 2, "stone_bricks")
    fill(C - 1, TOP + 1, C - 1, C + 1, TOP + 1, C + 1, "water", level=0)
    fill(C - 1, TOP, C - 1, C + 1, TOP, C + 1, "prismarine_bricks")
    fill(C, TOP + 1, C, C, TOP + 3, C, "chiseled_stone_bricks")
    put(C, TOP + 4, C, "sea_lantern")
    for dx, dz, f in ((0, -1, "north"), (0, 1, "south"), (1, 0, "east"), (-1, 0, "west")):
        put(C + dx, TOP + 4, C + dz, "stone_brick_stairs", facing=opposite(f), half="bottom", shape="straight", waterlogged=False)
    # 수반 테두리 위 꽃
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        put(C + dx, TOP + 2, C + dz, "potted_red_tulip" if dx > 0 else "potted_blue_orchid")
    # 가로등 8개
    for a in range(8):
        ang = a * math.pi / 4 + math.pi / 8
        lamp(round(C + math.cos(ang) * 7), round(C + math.sin(ang) * 7))
    # 벤치
    for (x, z, f) in ((C - 5, C - 6, "south"), (C + 5, C - 6, "south"), (C - 5, C + 6, "north"), (C + 5, C + 6, "north")):
        for k in (-1, 0, 1):
            put(x + k, TOP + 1, z, "spruce_stairs", facing=f, half="bottom", shape="straight", waterlogged=False)


def lamp(x, z, h=3, soul=False):
    fill(x, TOP + 1, z, x, TOP + h, z, "spruce_fence", north=False, south=False, east=False, west=False, waterlogged=False)
    put(x, TOP + h + 1, z, "soul_lantern" if soul else "lantern", hanging=False, waterlogged=False)


def opposite(f):
    return {"north": "south", "south": "north", "east": "west", "west": "east"}[f]


# ---------------------------------------------------------------- 건물 공통

def house(x1, z1, x2, z2, wall_h, wall, base, roof_stairs, roof_full, ridge_axis, frame="stripped_spruce_log", floor="spruce_planks"):
    """직사각형 건물: 기초, 기둥 틀, 벽, 박공 지붕. 문·창문은 호출한 쪽에서 뚫습니다."""
    y0 = TOP + 1
    fill(x1, TOP, z1, x2, TOP, z2, floor)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            border = x in (x1, x2) or z in (z1, z2)
            if not border:
                fill(x, y0, z, x, y0 + wall_h + 8, z, "air")
                continue
            corner = x in (x1, x2) and z in (z1, z2)
            for y in range(y0, y0 + wall_h):
                if corner:
                    put(x, y, z, frame, axis="y")
                elif y == y0:
                    put(x, y, z, base)
                else:
                    put(x, y, z, wall)
    # 처마 보
    yb = y0 + wall_h
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                axis = "x" if z in (z1, z2) and x not in (x1, x2) else "z"
                put(x, yb, z, frame, axis=axis)
    # 지붕 (한 칸 바깥으로 처마)
    if ridge_axis == "x":
        a1, a2, b1, b2 = x1 - 1, x2 + 1, z1 - 1, z2 + 1
    else:
        a1, a2, b1, b2 = z1 - 1, z2 + 1, x1 - 1, x2 + 1
    half = (b2 - b1) // 2
    for i in range(half + 1):
        y = yb + i
        lo, hi = b1 + i, b2 - i
        for a in range(a1, a2 + 1):
            for b, face in ((lo, "south" if ridge_axis == "x" else "east"), (hi, "north" if ridge_axis == "x" else "west")):
                if lo == hi:
                    x, z = (a, b) if ridge_axis == "x" else (b, a)
                    put(x, y, z, roof_full.replace("_stairs", "_slab") if roof_full.endswith("stairs") else roof_full)
                    continue
                x, z = (a, b) if ridge_axis == "x" else (b, a)
                put(x, y, z, roof_stairs, facing=face, half="bottom", shape="straight", waterlogged=False)
        # 박공 벽 채우기
        for b in range(lo + 1, hi):
            for a in (a1 + 1, a2 - 1):
                x, z = (a, b) if ridge_axis == "x" else (b, a)
                put(x, y, z, wall if i > 0 else frame, **({"axis": "y"} if i == 0 and "log" in frame else {}))
        if hi - lo == 2:  # 용마루 한 줄
            for a in range(a1, a2 + 1):
                x, z = (a, lo + 1) if ridge_axis == "x" else (lo + 1, a)
                put(x, y + 1, z, roof_full)
    return yb


def hanging_lantern(x, y, z, soul=False):
    put(x, y, z, "soul_lantern" if soul else "lantern", hanging=True, waterlogged=False)


# ---------------------------------------------------------------- 상점 (동쪽)

def market():
    x1, x2, z1, z2 = C + 12, C + 22, C - 6, C + 6
    yb = house(x1, z1, x2, z2, 5, "spruce_planks", "cobblestone", "dark_oak_stairs", "dark_oak_planks", "z")
    y0 = TOP + 1
    # 광장 쪽(서쪽 벽)을 넓게 터서 가게 앞면으로
    fill(x1, y0, z1 + 2, x1, y0 + 3, z2 - 2, "air")
    for z in (z1 + 1, z2 - 1):
        put(x1, y0, z, "spruce_planks")
    # 줄무늬 차양 (빨강/흰색)
    for z in range(z1 - 1, z2 + 2):
        for k, y in enumerate((yb - 1, yb - 2)):
            put(x1 - 1 - k, y, z, "red_wool" if z % 2 == 0 else "white_wool")
    # 가판대 (모드 상점 블록) + 진열 상자
    for z in (C - 3, C, C + 3):
        put(x1 + 2, y0, z, "wildrpg:market_stall")
    for z in (C - 4, C - 2, C + 2, C + 4):
        put(x1 + 2, y0, z, "barrel", facing="up", open=False)
    # 뒤쪽 창고
    fill(x2 - 1, y0, z1 + 1, x2 - 1, y0 + 1, z1 + 3, "barrel", facing="west", open=False)
    put(x2 - 1, y0, z2 - 1, "hay_block", axis="y")
    put(x2 - 1, y0 + 1, z2 - 1, "composter", level=0)
    put(x2 - 2, y0, z2 - 1, "chest", facing="west", type="single", waterlogged=False)
    # 창문
    for z in (C - 3, C + 3):
        fill(x2, y0 + 1, z, x2, y0 + 2, z, "glass")
    for x in (x1 + 3, x1 + 7):
        put(x, y0 + 2, z1, "glass")
        put(x, y0 + 2, z2, "glass")
    for z in (C - 3, C, C + 3):
        hanging_lantern(x1 + 4, yb + 1, z)
    # 가게 앞 화분·꽃
    for z in (z1 - 1, z2 + 1):
        put(x1 - 1, y0, z, "potted_azure_bluet")


# ---------------------------------------------------------------- 대장간 (서쪽)

def forge():
    x1, x2, z1, z2 = C - 22, C - 12, C - 6, C + 6
    yb = house(x1, z1, x2, z2, 5, "stone_bricks", "cobbled_deepslate", "deepslate_tile_stairs", "deepslate_tiles", "z",
               frame="dark_oak_log", floor="polished_deepslate")
    y0 = TOP + 1
    # 앞(동쪽) 벽을 반쯤 트인 작업장으로
    fill(x2, y0 + 1, z1 + 2, x2, y0 + 3, z2 - 2, "air")
    fill(x2, y0, z1 + 2, x2, y0, z2 - 2, "polished_deepslate_slab", type="bottom", waterlogged=False)
    fill(x2, y0, C - 1, x2, y0, C + 1, "air")  # 출입구
    # 화로 + 굴뚝 (뒤쪽 벽)
    fill(x1 - 1, y0, C - 2, x1 + 1, yb + 6, C + 2, "bricks")
    fill(x1, y0, C - 1, x1 + 1, y0 + 1, C + 1, "air")
    put(x1, y0, C, "lava_cauldron")
    put(x1, y0, C - 1, "magma_block")
    put(x1, y0, C + 1, "magma_block")
    put(x1 + 1, y0, C, "blast_furnace", facing="east", lit=True)
    fill(x1 - 1, yb + 7, C - 1, x1 - 1, yb + 7, C + 1, "campfire", lit=True, signal_fire=True, facing="east", waterlogged=False)
    fill(x1, yb + 7, C - 1, x1, yb + 7, C + 1, "campfire", lit=True, signal_fire=True, facing="east", waterlogged=False)
    # 작업대
    put(C - 16, y0, C, "wildrpg:forge_anvil")
    put(C - 16, y0, C - 3, "anvil", facing="north")
    put(C - 16, y0, C + 3, "smithing_table")
    put(x1 + 1, y0, z1 + 1, "grindstone", face="floor", facing="east")
    put(x1 + 1, y0, z2 - 1, "chest", facing="east", type="single", waterlogged=False)
    put(x2 - 1, y0, z1 + 1, "cauldron")
    put(x2 - 2, y0, z2 - 1, "barrel", facing="up", open=False)
    put(x2 - 1, y0, z2 - 1, "barrel", facing="up", open=False)
    # 창
    for x in (x1 + 3, x1 + 7):
        fill(x, y0 + 1, z1, x, y0 + 2, z1, "iron_block" if False else "glass")
        fill(x, y0 + 1, z2, x, y0 + 2, z2, "glass")
    for z in (C - 3, C + 3):
        hanging_lantern(C - 16, yb + 1, z)
    # 바깥 장작더미
    for z in (z1 - 1, z1 - 2):
        fill(x2 - 3, y0, z, x2 - 1, y0, z, "spruce_log", axis="x")
    put(x2 - 2, y0 + 1, z1 - 1, "spruce_log", axis="x")


# ---------------------------------------------------------------- 길드 회관 / 의뢰소 (남쪽)

def guild():
    x1, x2, z1, z2 = C - 7, C + 7, C + 12, C + 22
    yb = house(x1, z1, x2, z2, 6, "white_terracotta", "stone_bricks", "spruce_stairs", "spruce_planks", "x",
               frame="spruce_log")
    y0 = TOP + 1
    # 정문 (북쪽 = 광장 쪽)
    fill(C - 1, y0, z1, C + 1, y0 + 3, z1, "air")
    put(C - 1, y0 + 3, z1, "spruce_stairs", facing="east", half="top", shape="straight", waterlogged=False)
    put(C + 1, y0 + 3, z1, "spruce_stairs", facing="west", half="top", shape="straight", waterlogged=False)
    # 정문 옆 의뢰 게시판 (모드 블록) 두 개
    put(C - 3, y0, z1 - 1, "wildrpg:quest_board")
    put(C + 3, y0, z1 - 1, "wildrpg:quest_board")
    # 내부: 접수대, 책장, 독서대
    fill(C - 3, y0, z1 + 4, C + 3, y0, z1 + 4, "spruce_planks")
    fill(C - 3, y0 + 1, z1 + 4, C + 3, y0 + 1, z1 + 4, "spruce_slab", type="bottom", waterlogged=False)
    put(C, y0 + 1, z1 + 4, "wildrpg:quest_board")
    fill(x1 + 1, y0, z2 - 1, x2 - 1, y0 + 2, z2 - 1, "bookshelf")
    put(C, y0, z2 - 2, "lectern", facing="north", has_book=False, powered=False)
    for x in (x1 + 2, x2 - 2):
        put(x, y0, z1 + 2, "spruce_stairs", facing="south", half="bottom", shape="straight", waterlogged=False)
        put(x, y0, z1 + 7, "spruce_stairs", facing="north", half="bottom", shape="straight", waterlogged=False)
    # 창 (양옆, 2단)
    for z in (z1 + 3, z1 + 7):
        for x in (x1, x2):
            fill(x, y0 + 1, z, x, y0 + 3, z, "glass")
    for x in (C - 5, C + 5):
        fill(x, y0 + 1, z1, x, y0 + 3, z1, "glass")
    for x in (C - 4, C, C + 4):
        hanging_lantern(x, yb + 1, C + 17)
    # 앞 깃발 기둥
    for x in (C - 5, C + 5):
        lamp(x, z1 - 2, h=4)


# ---------------------------------------------------------------- 귀환 게이트 (북쪽)

GATE_Z1, GATE_Z2 = C - 24, C - 22   # 게이트 판 (LobbyManager 와 맞출 것)


def gate():
    y0 = TOP + 1
    zc = C - 23
    # 받침
    fill(C - 4, TOP, zc - 3, C + 4, TOP, zc + 3, "polished_blackstone_bricks")
    fill(C - 1, TOP, GATE_Z1, C + 1, TOP, GATE_Z2, "crying_obsidian")
    # 기둥
    for x in (C - 3, C + 3):
        fill(x, y0, zc - 1, x, y0 + 6, zc + 1, "polished_blackstone_bricks")
        fill(x, y0 + 2, zc, x, y0 + 4, zc, "amethyst_block")
        put(x, y0 + 7, zc, "chiseled_polished_blackstone")
    # 아치
    fill(C - 2, y0 + 6, zc - 1, C + 2, y0 + 6, zc + 1, "polished_blackstone_bricks")
    fill(C - 1, y0 + 7, zc, C + 1, y0 + 7, zc, "polished_blackstone_bricks")
    put(C, y0 + 8, zc, "crying_obsidian")
    put(C - 2, y0 + 5, zc, "polished_blackstone_stairs", facing="east", half="top", shape="straight", waterlogged=False)
    put(C + 2, y0 + 5, zc, "polished_blackstone_stairs", facing="west", half="top", shape="straight", waterlogged=False)
    hanging_lantern(C, y0 + 5, zc, soul=True)
    # 자수정 장식
    for x, z in ((C - 4, zc - 3), (C + 4, zc - 3), (C - 4, zc + 3), (C + 4, zc + 3)):
        put(x, y0, z, "amethyst_block")
        put(x, y0 + 1, z, "amethyst_cluster", facing="up", waterlogged=False)
    for x in (C - 3, C + 3):
        lamp(x, zc + 5, soul=True)


# ---------------------------------------------------------------- 나무·정원

def tree(x, z, kind="oak", h=5):
    log = {"oak": "oak_log", "cherry": "cherry_log", "spruce": "spruce_log"}[kind]
    leaves = {"oak": "oak_leaves", "cherry": "cherry_leaves", "spruce": "spruce_leaves"}[kind]
    fill(x, TOP + 1, z, x, TOP + h, z, log, axis="y")
    top = TOP + h
    for dy in range(-2, 3):
        rad = 2.6 if dy <= 0 else 1.8 if dy == 1 else 1.0
        if kind == "spruce":
            rad = [2.5, 2.0, 1.5, 1.0, 0.6][dy + 2]
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if dx * dx + dz * dz <= rad * rad and (dx, dz) != (0, 0) or (dy > 0 and dx == 0 and dz == 0):
                    if get(x + dx, top + dy, z + dz) is None and rnd.random() > 0.08:
                        put(x + dx, top + dy, z + dz, leaves, persistent=True, distance=1, waterlogged=False)


def gardens():
    spots = [
        (C - 16, C - 18, "cherry"), (C + 16, C - 18, "cherry"), (C - 19, C - 13, "oak"), (C + 19, C - 13, "oak"),
        (C - 16, C + 18, "oak"), (C + 16, C + 18, "spruce"), (C - 20, C + 13, "spruce"), (C + 20, C + 12, "cherry"),
        (C - 10, C - 14, "oak"), (C + 10, C - 14, "oak"), (C - 23, C - 4, "spruce"), (C + 24, C + 3, "spruce"),
    ]
    for x, z, k in spots:
        tree(x, z, k, h=5 if k != "spruce" else 6)
    flowers = ["poppy", "dandelion", "cornflower", "oxeye_daisy", "allium", "azure_bluet", "short_grass", "short_grass", "short_grass"]
    for x in range(SIZE):
        for z in range(SIZE):
            if get(x, TOP, z) == "minecraft:grass_block" and get(x, TOP + 1, z) is None and rnd.random() < 0.06:
                put(x, TOP + 1, z, rnd.choice(flowers))
    # 예정 부지 표시 (은행·옷장·던전 게이트) : 돌 테두리만
    for (cx, cz) in ((C + 13, C - 14), (C - 13, C + 14), (C + 13, C + 14)):
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if max(abs(dx), abs(dz)) == 3:
                    put(cx + dx, TOP, cz + dz, "mossy_stone_bricks")
                else:
                    put(cx + dx, TOP, cz + dz, "coarse_dirt")
                put(cx + dx, TOP + 1, cz + dz, "air")
        put(cx, TOP + 1, cz, "scaffolding", bottom=False, distance=0, waterlogged=False)
        put(cx, TOP + 2, cz, "scaffolding", bottom=False, distance=0, waterlogged=False)


# ---------------------------------------------------------------- 출력

def build():
    island()
    plaza()
    market()
    forge()
    guild()
    gate()
    gardens()
    # 흙길 위에 꽃이 덮이지 않도록 정리
    for (x, y, z), (n, _) in list(blocks.items()):
        below = get(x, y - 1, z)
        if y == TOP + 1 and below in ("minecraft:dirt_path", "minecraft:gravel", "minecraft:cobblestone") and n.split(":")[1] in (
                "poppy", "dandelion", "cornflower", "oxeye_daisy", "allium", "azure_bluet", "short_grass"):
            put(x, y, z, "air")
        # 잔디 위에 블록이 있으면 흙으로 (잔디가 죽은 것처럼 보이지 않게 그대로 두지만 dirt_path 는 위가 비어야 함)
        if n == "minecraft:dirt_path" and get(x, y + 1, z) not in (None,):
            blocks[(x, y, z)] = ("minecraft:dirt", {})


# --- NBT 쓰기 (외부 라이브러리 없이) ---

def _s(v: str) -> bytes:
    b = v.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _tag(t, name, payload):
    return bytes([t]) + _s(name) + payload


def _int(n):
    return struct.pack(">i", n)


def _compound(items):
    return b"".join(items) + b"\x00"


def _list_compound(cs):
    return bytes([10]) + _int(len(cs)) + b"".join(cs)


def _list_int(vals):
    return bytes([3]) + _int(len(vals)) + b"".join(_int(v) for v in vals)


def write_nbt(path):
    palette: list[tuple[str, tuple]] = []
    index = {}
    entries = []
    for (x, y, z), (name, props) in sorted(blocks.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
        key = (name, tuple(sorted(props.items())))
        if key not in index:
            index[key] = len(palette)
            palette.append(key)
        entries.append(_compound([_tag(9, "pos", _list_int([x, y, z])), _tag(3, "state", _int(index[key]))]))
    pal = []
    for name, props in palette:
        items = [_tag(8, "Name", _s(name))]
        if props:
            items.append(_tag(10, "Properties", _compound([_tag(8, k, _s(v)) for k, v in props])))
        pal.append(_compound(items))
    root = _compound([
        _tag(3, "DataVersion", _int(DATA_VERSION)),
        _tag(9, "size", _list_int([SIZE, HEIGHT, SIZE])),
        _tag(9, "palette", _list_compound(pal)),
        _tag(9, "blocks", _list_compound(entries)),
        _tag(9, "entities", bytes([10]) + _int(0)),
    ])
    data = _tag(10, "", root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wb") as f:
        f.write(data)
    return len(entries), len(palette)


if __name__ == "__main__":
    build()
    out = os.path.join(ROOT, "src/main/resources/data/wildrpg/structure/lobby_town.nbt")
    n, p = write_nbt(out)
    print(f"blocks={n} palette={p} -> {out}")
    if "--no-preview" not in sys.argv:
        sys.path.insert(0, HERE)
        import preview
        preview.render(blocks, SIZE, HEIGHT, os.path.join(ROOT, "design/lobby"))
