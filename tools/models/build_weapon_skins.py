"""Generate in-hand item resources from the six Blockbench weapon models in the art catalog."""
import base64
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/wildrpg"
SOURCES = ROOT / "design/art-catalog/models/cosmetics"
# Grip pivots are in the editable Blockbench model's units.
WEAPONS = {
    "magma_greatsword": ("magma-sword", (0, 1.13, .18), 1.85, "blade"),
    "frost_longbow": ("frost-bow", (-3.32, 0, 0), 1.20, "bow"),
    "void_scythe": ("void-scythe", (0, 1.65, .18), 1.75, "blade"),
    "strawberry_sword": ("strawberry-sword", (0, 1.13, .18), 1.85, "blade"),
    "vine_bow": ("wildflower-bow", (-3.32, 0, 0), 1.20, "bow"),
    "carrot_trident": ("carrot-trident", (0, -2, 0), 1.18, "trident"),
}
# Paired first/third person transforms hold the grip at the model origin.
DISPLAY = {
    "blade": ([0, -90, 43], [0, 90, -43]),
    "bow": ([-75, -100, -36], [-75, 100, 36]),
    "trident": ([0, 60, 0], [0, -60, 0]),
}


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def lit_elements(source):
    light_groups = {group["uuid"] for group in source["groups"] if group["name"].startswith("light ·")}
    # These models have flat groups and omit the empty player reference group.
    return {child for group in source["outliner"] if isinstance(group, dict) and group["uuid"] in light_groups
            for child in group["children"]}


def display_for(kind):
    right, left = DISPLAY[kind]
    # The art catalog bows are wider behind the grip. Bring the string into the first-person frame.
    yaw, roll = (-69, 15) if kind == "bow" else (-90, 25)
    translation = [-2.45, 3.4, 1.1] if kind == "bow" else [1.1, 2.2, 1.1]
    scale = [.58 if kind == "bow" else .72] * 3
    return {
        "firstperson_righthand": {"rotation": [0, yaw, roll], "translation": translation, "scale": scale},
        "firstperson_lefthand": {"rotation": [0, -yaw, -roll], "translation": translation, "scale": scale},
        "thirdperson_righthand": {"rotation": right, "scale": [.87] * 3},
        "thirdperson_lefthand": {"rotation": left, "scale": [.87] * 3},
    }


def stretched_string(element, pull):
    pivot = element["origin"]
    theta = math.radians(element["rotation"][2])

    def end(y):
        offset = y - pivot[1]
        return (pivot[0] - math.sin(theta) * offset, pivot[1] + math.cos(theta) * offset)

    tips = [end(element[key][1]) for key in ("from", "to")]
    notch = (pivot[0] + pull, pivot[1])
    for tip in tips:
        dx, dy = notch[0] - tip[0], notch[1] - tip[1]
        mx, my = (tip[0] + notch[0]) / 2, (tip[1] + notch[1]) / 2
        half = math.hypot(dx, dy) / 2
        yield {**element, "from": [mx - .105, my - half, -.105], "to": [mx + .105, my + half, .105],
               "origin": [mx, my, 0], "rotation": [0, 0, math.degrees(math.atan2(-dx, dy))]}


def convert_element(source, grip, scale, uv_scale, is_lit):
    def point(v):
        return [round(8 + (a - b) * scale, 4) for a, b in zip(v, grip, strict=True)]

    element = {
        "from": point(source["from"]),
        "to": point(source["to"]),
        "faces": {
            face: {"uv": [round(u * uv_scale[i % 2], 4) for i, u in enumerate(data["uv"])], "texture": "#skin",
                   **({"rotation": data["rotation"]} if data.get("rotation") else {})}
            for face, data in source["faces"].items() if data.get("texture") is not None
        },
    }
    rotation = source.get("rotation", [0, 0, 0])
    if any(rotation):
        element["rotation"] = {"origin": point(source["origin"]), **dict(zip("xyz", rotation, strict=True))}
    if is_lit:
        element["light_emission"] = 11
    return element


def item_model(name):
    return {"type": "minecraft:model", "model": f"wildrpg:item/weapon_skin/{name}"}


def build(name, spec):
    source_name, grip, scale, kind = spec
    source = json.loads((SOURCES / (source_name + ".bbmodel")).read_text(encoding="utf-8"))
    texture, = source["textures"]
    dst = ASSETS / f"textures/item/weapon_skin/{name}.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(base64.b64decode(texture["source"].partition(",")[2], validate=True))
    uv_scale = (16 / source["resolution"]["width"], 16 / source["resolution"]["height"])
    light = lit_elements(source)
    stages = (("", 0),) if kind != "bow" else (("", 0), ("_draw_0", .85), ("_draw_1", 1.65), ("_draw_2", 2.35))
    for suffix, pull in stages:
        elements = []
        for element in source["elements"]:
            shapes = stretched_string(element, pull) if pull and element["name"] == "bow string" else (element,)
            elements.extend(convert_element(shape, grip, scale, uv_scale, element["uuid"] in light) for shape in shapes)
        texture_id = f"wildrpg:item/weapon_skin/{name}"
        dump(ASSETS / f"models/item/weapon_skin/{name}{suffix}.json", {
            "gui_light": "front", "ambientocclusion": False,
            "textures": {"skin": texture_id, "particle": texture_id},
            "display": display_for(kind), "elements": elements,
        })
    model = item_model(name)
    if kind == "bow":
        model = {
            "type": "minecraft:condition", "property": "minecraft:using_item", "on_false": model,
            "on_true": {
                "type": "minecraft:range_dispatch", "property": "minecraft:use_duration", "scale": .05,
                "fallback": item_model(name + "_draw_0"),
                "entries": [
                    {"threshold": .65, "model": item_model(name + "_draw_1")},
                    {"threshold": .9, "model": item_model(name + "_draw_2")},
                ],
            },
        }
    dump(ASSETS / f"items/weapon_skin/{name}.json", {"model": model})


if __name__ == "__main__":
    for weapon, spec in WEAPONS.items():
        build(weapon, spec)
