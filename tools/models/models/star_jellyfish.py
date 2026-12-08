"""별빛 해파리: 모서리가 깎인 유리빛 갓, 네 리본 촉수와 별 코어."""
from kit import glow, R
from paint import form, pick
from vox import Model

LAVENDER = R('#a38ad5')
MINT = R('#8dccc1')
RIM = R('#b8a6df')
GLINT = (216, 244, 235)


def glass(t):
    x, y, z = t.p
    tint = MINT if (x + z) / 2 > (y - 9.5) * .55 else LAVENDER
    if t.face == 'top' and (x + z > 0 or abs(x - z) <= 1):
        tint = MINT
    if t.face in ('front', 'back', 'west', 'east'):
        if (t.fy == 0 and t.fx in (2, 3)) or (t.fy == 1 and t.fx == t.fw - 3):
            return GLINT, False
        if y < 8:
            tint = RIM
    return pick(tint, form(t, .7, .55, .5) + (y - 8) * .18), False


def ribbon(t):
    y = t.p[1]
    return pick(MINT if int(y / 2) % 2 else LAVENDER, form(t, .7, .6, .3) + .3), False


def build():
    m = Model('star_jellyfish', 'pets', seed=47)
    body = m.bone('body', pivot=(0, 8.5, 0))
    cap = m.bone('cap', body, pivot=(0, 8.3, 0))
    # 단면의 대각 모서리는 텍스처 구멍 대신 실제 복셀 폭을 줄여 만듦.
    for width, y, height in ((10, 7.2, 1), (12, 8.15, 1), (10, 9.1, 2), (8, 11, 2), (6, 12.85, 1)):
        m.cbox(cap, 0, y, 0, (width, height, width - 2), glass)
        for side in (-1, 1):
            m.cbox(cap, 0, y, side * (width - 1) / 2, (width - 2, height, 1), glass)

    core = m.bone('core', body, pivot=(0, 5.85, -.6))
    m.cbox(core, 0, 3.65, -.6, (1, 4, 1), glow('#ffe7a3', .45))
    m.cbox(core, 0, 4.75, -.6, (3, 2, 1), glow('#ffe19a', .2))
    m.cbox(core, 0, 4.75, -.6, (1, 2, 3), glow('#ffce76', .35))

    for i, (x, z) in enumerate(((-3.9, -3.9), (3.9, -3.9), (-3.9, 3.9), (3.9, 3.9))):
        direction = 1 if x > 0 else -1
        root = m.bone(f'tentacle{i}_0', body, (x, 7.7, z), (4 if z > 0 else -4, 0, 10 * direction))
        m.cbox(root, x, 4.35, z, (2, 4, 1), ribbon)
        mid = m.bone(f'tentacle{i}_1', root, (x, 4.55, z), (0, 0, -34 * direction))
        m.cbox(mid, x, 2.35, z, (2, 3, 1), ribbon)
        tip = m.bone(f'tentacle{i}_2', mid, (x, 2.5, z), (6, 0, 37 * direction))
        m.cbox(tip, x, .75 if i % 3 else .25, z, (1, 2, 1), ribbon)
    return m
