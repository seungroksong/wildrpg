"""정예 장식을 사람형 몹(좀비 크기) 위에 얹은 미리보기 → design/models/elite/elite_preview.png"""
import copy
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'weapons'))
import build_elite as be  # noqa: E402
from wkit import Atlas, Box, Mat, Weapon, ROOT  # noqa: E402

NAMES = {'fire': '화염', 'frost': '서리', 'thorns': '가시', 'vampire': '흡혈', 'swift': '질주'}


def compose(crown, ring):
    mob = [Mat('skin', 'stone', '#4f7a43'), Mat('shirt', 'flat', '#2f6f8f'), Mat('pants', 'flat', '#3a3f7a')]
    w = Weapon('combo', 'combo', mob + [m for _, m in crown.mats.values()] + [m for _, m in ring.mats.values()])
    # 좀비 크기 (발 0, 머리 꼭대기 32), x/z 가운데 8
    w.box((4, 24, 4), (12, 32, 12), 'skin')
    w.box((4, 12, 6), (12, 24, 10), 'shirt')
    w.box((0, 12, 6), (4, 24, 10), 'skin')
    w.box((12, 12, 6), (16, 24, 10), 'skin')
    w.box((4, 0, 6), (8, 12, 10), 'pants')
    w.box((8, 0, 6), (12, 12, 10), 'pants')
    for src, dy in ((crown, 32 - 6 + 1.0), (ring, -8 + .2)):
        for bx in src.boxes:
            nb = Box([bx.a[0], bx.a[1] + dy, bx.a[2]], [bx.b[0], bx.b[1] + dy, bx.b[2]], bx.mat)
            if bx.rot:
                ax, ang, org = bx.rot
                nb.rot = (ax, ang, [org[0], org[1] + dy, org[2]])
            w.boxes.append(nb)
    return w


if __name__ == '__main__':
    tiles = []
    for name in be.AFFIX:
        crown, ring = getattr(be, name)()
        w = compose(crown, ring)
        atlas = Atlas([w])
        tiles.append((name, w.render(atlas, 30, -18, 420)))
    sheet = Image.new('RGB', (420 * len(tiles), 460), (30, 32, 44))
    d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(tiles):
        sheet.paste(im, (i * 420, 40))
        d.text((i * 420 + 12, 12), name, fill=(240, 220, 160))
    out = os.path.join(ROOT, 'design', 'models', 'elite', 'elite_preview.png')
    sheet.save(out)
    print(out)
