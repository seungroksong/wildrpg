"""기능 블록(은행 금고·던전 게이트·옷장 거울)의 16x16 손도트 텍스처와 블록 JSON 을 만든다.

실행: python tools/blocks/make_blocks.py  (저장소 루트에서)
블록 하나 = side/top/bottom 텍스처 + cube_bottom_top 모델 + blockstate + items + 드롭 테이블.
"""
import json
import os
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources")
TEX = os.path.join(ROOT, "assets", "wildrpg", "textures", "block")


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def canvas(fill):
    return Image.new("RGBA", (16, 16), hexc(fill))


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), hexc(c))


def border(img, x0, y0, x1, y1, light, dark):
    rect(img, x0, y0, x1, y0, light)
    rect(img, x0, y0, x0, y1, light)
    rect(img, x0, y1, x1, y1, dark)
    rect(img, x1, y0, x1, y1, dark)


def noise(img, colors, seed):
    # 고정 패턴 얼룩: 같은 입력이면 같은 그림
    s = seed
    for y in range(16):
        for x in range(16):
            s = (s * 1103515245 + 12345) & 0x7FFFFFFF
            if s % 7 == 0 and img.getpixel((x, y)) == hexc(colors[0]):
                img.putpixel((x, y), hexc(colors[1 + (s >> 8) % (len(colors) - 1)]))


# ---------- 은행 금고: 짙은 강철 몸통 + 금테 + 금 다이얼 ----------
def bank_vault():
    side = canvas("#3a3f48")
    noise(side, ["#3a3f48", "#434955", "#33373f"], 7)
    border(side, 0, 0, 15, 15, "#ffe27a", "#9a6b1c")
    border(side, 1, 1, 14, 14, "#c8952b", "#7a5414")
    rect(side, 3, 3, 12, 12, "#2a2e35")
    border(side, 3, 3, 12, 12, "#5a616d", "#1c1f24")
    # 다이얼 (금 고리 + 눈금 + 중심)
    for x, y in [(6, 5), (7, 5), (8, 5), (9, 5), (5, 6), (10, 6), (5, 7), (10, 7), (5, 8), (10, 8), (5, 9), (10, 9),
                 (6, 10), (7, 10), (8, 10), (9, 10)]:
        side.putpixel((x, y), hexc("#f2c14e"))
    rect(side, 6, 6, 9, 9, "#8a5f16")
    rect(side, 7, 7, 8, 8, "#ffe9a0")
    side.putpixel((7, 6), hexc("#fff4c8"))
    # 손잡이와 리벳
    rect(side, 11, 7, 12, 8, "#d9a640")
    for x, y in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        side.putpixel((x, y), hexc("#fff0a8"))

    top = canvas("#40464f")
    noise(top, ["#40464f", "#4a515c", "#383d45"], 3)
    border(top, 0, 0, 15, 15, "#ffe27a", "#9a6b1c")
    border(top, 1, 1, 14, 14, "#c8952b", "#7a5414")
    rect(top, 4, 4, 11, 11, "#2f343b")
    border(top, 4, 4, 11, 11, "#c8952b", "#7a5414")
    rect(top, 7, 6, 8, 9, "#f2c14e")
    for x, y in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        top.putpixel((x, y), hexc("#fff0a8"))

    bottom = canvas("#2a2e35")
    border(bottom, 0, 0, 15, 15, "#9a6b1c", "#5c3f0c")
    return {"side": side, "top": top, "bottom": bottom}


# ---------- 옷장 거울: 짙은 원목 테 + 은빛 거울 + 분홍 리본 ----------
def wardrobe_mirror():
    side = canvas("#4a2f1e")
    noise(side, ["#4a2f1e", "#55372a", "#3f2718"], 11)
    border(side, 0, 0, 15, 15, "#8a5a3a", "#2a1a10")
    rect(side, 3, 3, 12, 13, "#9fc4d6")
    border(side, 2, 2, 13, 14, "#d9b46a", "#7a5a24")
    # 거울 반사 줄무늬
    for i in range(4):
        side.putpixel((4 + i, 10 - i), hexc("#e8f6ff"))
        side.putpixel((5 + i, 12 - i), hexc("#d2ecf8"))
    rect(side, 9, 4, 11, 5, "#b9d9e8")
    # 리본
    rect(side, 6, 0, 9, 1, "#ff8fb8")
    side.putpixel((7, 2), hexc("#e0608f"))
    side.putpixel((8, 2), hexc("#e0608f"))
    top = canvas("#4a2f1e")
    noise(top, ["#4a2f1e", "#55372a", "#3f2718"], 5)
    border(top, 0, 0, 15, 15, "#d9b46a", "#7a5a24")
    rect(top, 6, 6, 9, 9, "#ff8fb8")
    bottom = canvas("#3f2718")
    border(bottom, 0, 0, 15, 15, "#8a5a3a", "#2a1a10")
    return {"side": side, "top": top, "bottom": bottom}


# ---------- 던전 게이트: 흑암 틀 + 보라 소용돌이 ----------
def dungeon_gate():
    side = canvas("#1e1626")
    noise(side, ["#1e1626", "#2a1f36", "#160f1d"], 17)
    border(side, 0, 0, 15, 15, "#5b4a6e", "#0c0810")
    rect(side, 3, 2, 12, 15, "#2a0f45")
    # 아치 모양 입구
    for x, y in [(3, 2), (12, 2), (3, 3), (12, 3)]:
        side.putpixel((x, y), hexc("#1e1626"))
    swirl = ["#6a1fb0", "#8f3ce0", "#b46cff", "#e0b8ff"]
    for r, c in zip(range(4), swirl):
        for x in range(4 + r, 12 - r):
            side.putpixel((x, 4 + r * 2), hexc(c))
            side.putpixel((x, 14 - r * 2), hexc(c if r < 3 else "#b46cff"))
    rect(side, 7, 8, 8, 9, "#ffffff")
    for x, y in [(1, 4), (14, 6), (1, 11), (14, 12)]:
        side.putpixel((x, y), hexc("#c48cff"))
    top = canvas("#1e1626")
    border(top, 0, 0, 15, 15, "#5b4a6e", "#0c0810")
    rect(top, 4, 4, 11, 11, "#6a1fb0")
    rect(top, 6, 6, 9, 9, "#b46cff")
    rect(top, 7, 7, 8, 8, "#e0b8ff")
    bottom = canvas("#160f1d")
    border(bottom, 0, 0, 15, 15, "#5b4a6e", "#0c0810")
    return {"side": side, "top": top, "bottom": bottom}


BLOCKS = {
    "bank_vault": bank_vault,
    "wardrobe_mirror": wardrobe_mirror,
    "dungeon_gate": dungeon_gate,
}


def write_block(name, faces):
    os.makedirs(TEX, exist_ok=True)
    for face, img in faces.items():
        img.save(os.path.join(TEX, f"{name}_{face}.png"))
    files = {
        f"assets/wildrpg/models/block/{name}.json": {
            "parent": "minecraft:block/cube_bottom_top",
            "textures": {f: f"wildrpg:block/{name}_{f}" for f in ("top", "bottom", "side")},
        },
        f"assets/wildrpg/blockstates/{name}.json": {"variants": {"": {"model": f"wildrpg:block/{name}"}}},
        f"assets/wildrpg/items/{name}.json": {"model": {"type": "minecraft:model", "model": f"wildrpg:block/{name}"}},
        f"data/wildrpg/loot_table/blocks/{name}.json": {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"wildrpg:{name}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        },
    }
    for rel, obj in files.items():
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    for name, fn in BLOCKS.items():
        write_block(name, fn())
        print("wrote", name)
