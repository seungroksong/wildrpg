"""이끼 거인 (보스, 골렘 뼈대). 이끼 낀 조약돌 몸, 비대칭 팔(오른쪽 바위 주먹 / 왼쪽 수정 팔), 가슴의 초록 수정 코어."""
from paint import ramp, pick, form, tex_jitter, cells, vnoise, h3, ao, with_decal
from kit import wood
from vox import Model

STONE = ramp('#7b7f75', spread=0.17)
DEEP = ramp('#4e524c', spread=0.18)
MOSS = ramp('#557a3a', spread=0.15, hue=0.06)
VINE = ramp('#3f6e2c', spread=0.16)
CRYSTAL = ramp('#4fe08a', spread=0.2, hue=0.03)
FLOWER = ramp('#e8d36a', spread=0.15)


def stone(moss=1.0, base=STONE, cell=5.5, seed=3):
    """조약돌 + 이끼 덮개. moss: 위에서 얼마나 깊이 이끼가 흘러내리는지 (0 = 없음)."""
    def m(t):
        p = t.p
        if moss > 0 and t.face != 'bottom':
            if t.face == 'top':
                cover = vnoise(p, 3, seed + 7) > 0.55 - 0.12 * moss
                depth = 0
            else:
                depth = t.cube.top() - p[1]
                drip = 5 if h3(p[0] + 0.5 * (t.face in ('front', 'back')), 0, p[2] + 0.5 * (t.face in ('west', 'east')), seed + 9) > 0.86 else 0
                thr = moss * (0.6 + 2.4 * vnoise(p, 2.6, seed + 5) + drip)
                cover = depth < thr
            if cover:
                lv = (vnoise(p, 2.2, seed + 11) - 0.5) * 2.2 + tex_jitter(t, seed, 0.4)
                lv += 0.6 if t.face == 'top' else (0.3 if t.fy == 0 else -0.2)
                if t.face != 'top' and depth > thr - 1.2:
                    lv -= 0.9
                return pick(MOSS, lv), False
        d1, d2, cid = cells(p, cell, seed)
        if d2 - d1 < 0.9:
            return pick(base, -2.0 + form(t, 0.3, 0.3, 0) * 0.5), False
        lv = (cid - 0.5) * 0.8 + (0.7 - d1 / cell) * 0.9 + form(t, 0.6, 0.6, 0.3) + tex_jitter(t, seed, 0.18) + ao(t, 0, 8, 0.6)
        if d2 - d1 < 1.6 and h3(cid * 97, 0, 0) > 0.4:
            lv -= 0.5
        return pick(base, lv), False
    return m


def crystal(t):
    """테두리는 어두운 수정, 안쪽만 발광."""
    if t.face == 'bottom':
        return pick(CRYSTAL, -1.5), False
    edge = t.fx == 0 or t.fx == t.fw - 1
    lv = 1.0 if t.face == 'top' else (0.4 - 1.6 * t.fy / max(1, t.fh) - (0.6 if edge else 0))
    return pick(CRYSTAL, lv + (0.8 if t.fy == 0 and not edge else 0)), True


SPORE = ramp('#b6e65c', spread=0.22, hue=0.03)


def spore_core(t):
    """연두빛 포자 코어: 가운데가 가장 밝고 바깥 테두리는 어둡게, 포자 점이 박힘."""
    if t.face == 'bottom':
        return pick(SPORE, -1.4), False
    cx, cy = (t.fw - 1) / 2, (t.fh - 1) / 2
    d = max(abs(t.fx - cx) / max(1, cx), abs(t.fy - cy) / max(1, cy))
    lv = 1.6 - 2.2 * d + (0.6 if h3(*t.p, 31) > 0.8 else 0)
    return pick(SPORE, lv), True


def moss_slab(t):
    """이끼 처마: 위는 밝은 이끼, 옆·아래는 어둡게 늘어진 이끼."""
    lv = (vnoise(t.p, 2.2, 11) - 0.5) * 2 + tex_jitter(t, 6, 0.3)
    lv += 0.7 if t.face == 'top' else -0.9
    return pick(MOSS, lv), False


def vine(t):
    leaf = h3(t.p[0], t.p[1], t.p[2], 21) > 0.62
    if leaf:
        return pick(MOSS, 1.2 + tex_jitter(t, 4, 0.3)), False
    return pick(VINE, form(t, 0.4, 0.3, 0) + tex_jitter(t, 5, 0.5)), False


def flower(t):
    if t.face == 'top':
        return pick(FLOWER, 0.5 + (0.8 if (t.fx + t.fy) % 2 else 0)), False
    return pick(VINE, 0.4), False


def eyes(t):
    """얼굴 앞면: 가로로 긴 발광 눈 두 개 + 아래 어두운 입 틈."""
    if t.face != 'front':
        return None
    fx, fy, fw = t.fx, t.fy, t.fw
    if fy == 3 and (1 <= fx <= 3 or fw - 4 <= fx <= fw - 2):
        return pick(CRYSTAL, 1.6), True
    if fy == 4 and (fx in (2, fw - 3)):
        return pick(CRYSTAL, 0.2), True
    if fy == 7 and 3 <= fx <= fw - 4:
        return pick(DEEP, -2), False
    return None


def build():
    m = Model('moss_colossus', 'bosses', seed=3)  # 게임 크기는 보스 SCALE 1.7 (약 5블록)
    body = m.bone('body', pivot=(0, 16, 1))
    # 골반·허리는 좁게, 가슴은 넓고 앞으로 굽은 골렘 체형
    m.box(body, (-8, 13, -3), (16, 6, 9), stone(0.2, DEEP))
    m.box(body, (-9, 18, -4), (18, 6, 11), stone(0.3))
    chest = m.bone('chest', body, pivot=(0, 23, 1), rot=(-8, 0, 0))
    m.box(chest, (-12, 23, -6), (24, 13, 14), stone(0.9))
    m.box(chest, (-10, 35, 0), (20, 3, 9), stone(2.0, seed=5))
    m.box(chest, (-13, 38, -7), (26, 1, 17), moss_slab)
    for x, z, h in [(-13, -7, 6), (-6, -7, 3), (9, -7, 5), (12, 4, 7), (-13, 6, 4)]:
        m.box(chest, (x, 38 - h, z), (1, h, 1), vine)
    # 가슴 수정 코어: 어두운 돌 테두리 + 수정 세 개
    for side in (-1, 1):
        arch = m.bone(f'core_arch_{side}', chest, pivot=(side * 4, 27, -8), rot=(0, 0, side * 18))
        m.box(arch, (side * 4 - 1.5, 23, -9.1), (3, 9, 3), stone(0.55, DEEP, 3.2, 42))
        m.box(chest, (side * 4.5 - 2, 31, -8.4), (4, 2, 3), stone(1.2, cell=3, seed=43))
    m.box(chest, (-3.5, 22.4, -8.2), (7, 2, 2), stone(.25, DEEP, 3.2, 44))
    m.box(chest, (-3, 24, -7), (6, 6, 1), lambda t: (pick(CRYSTAL, -1.6), False))
    core = m.bone('core', chest, pivot=(0, 27, -9))
    m.box(core, (-2.5, 24.5, -11), (5, 5, 4), spore_core)
    shard = m.bone('core_shard_r', chest, pivot=(-2, 25, -8), rot=(0, 0, 30))
    m.box(shard, (-3, 25, -9), (2, 3, 2), crystal)
    shard = m.bone('core_shard_l', chest, pivot=(2, 25, -8), rot=(0, 0, -25))
    m.box(shard, (1, 25, -9), (2, 3, 2), crystal)
    # 등 바위 + 등에서 솟은 수정
    m.box(chest, (-10, 27, 8), (8, 9, 4), stone(1.2, seed=8))
    m.box(chest, (2, 25, 8), (8, 11, 4), stone(1.2, seed=9))
    for i, (x, z, h, r) in enumerate([(-5, 3, 7, (-20, 0, 20)), (5, 5, 5, (-25, 0, -25)), (0, 8, 4, (-40, 0, 5))]):
        b = m.bone(f'back_crystal_{i}', chest, pivot=(x, 38, z), rot=r)
        m.box(b, (x - 1, 38, z - 1), (2, h, 2), crystal)
    # 덩굴: 가슴 아래에서 늘어짐
    for x, y0, h in [(-11, 17, 6), (-7, 20, 3), (8, 18, 5)]:
        m.box(chest, (x, y0, -7), (1, h, 1), vine)
    # 등과 가슴을 감는 뿌리와 어깨 선반의 버섯은 돌과 다른 윤곽을 만듦.
    for i, (x, y, z, length, tilt) in enumerate((
        (-8.6, 22, -7.9, 12, -32), (7.5, 26, -7.75, 11, 27), (-4, 20, 10.4, 15, -22),
        (4.8, 23, 10.75, 13, 36),
    )):
        root = m.bone(f'root_{i}', chest, pivot=(x, y, z), rot=(0, 0, tilt))
        m.cbox(root, x, y, z, (2, length, 2), wood('#624a37', 50 + i))
        m.cbox(root, x + 1.2, y + length - 4, z, (1, 6, 1), vine)
    for x, z, height, size in ((-10, 6, 3, 4), (-7, 9, 2, 3), (9, 7, 2, 3)):
        m.cbox(chest, x, 38.5, z, (1, height, 1), wood('#8b7051', 57))
        m.cbox(chest, x, 38 + height, z, (size, 2, size), stone(0, ramp('#b78952'), 3.2, 58))
    # 머리: 어깨 사이 앞쪽에 낮게 박힌 머리
    head = m.bone('head', chest, pivot=(0, 35, -5))
    m.box(head, (-5, 33, -14), (10, 10, 9), with_decal(stone(0.5, seed=12), eyes))
    m.box(head, (-6, 40, -15), (12, 2, 3), stone(1.5, seed=13))
    m.box(head, (-4, 31, -13), (8, 2, 6), stone(0, DEEP))
    m.box(head, (-6, 43, -15), (12, 1, 10), moss_slab)
    for x, h in [(-6, 3), (5, 2)]:
        m.box(head, (x, 43 - h, -15), (1, h, 1), vine)
    for x, h in [(-3, 3), (2, 4)]:
        m.box(head, (x, 31 - h, -13), (1, h, 1), vine)
    sprout = m.bone('sprout', head, pivot=(1, 44, -9), rot=(0, 0, -15))
    m.box(sprout, (1, 44, -9), (1, 4, 1), vine)
    m.box(sprout, (-1, 47, -9), (2, 1, 1), lambda t: (pick(MOSS, 1.3), False))
    m.box(sprout, (2, 48, -9), (2, 1, 1), lambda t: (pick(MOSS, 1.6), False))
    m.box(head, (-3, 44, -8), (1, 1, 1), flower)
    # 다리
    for side, name in ((-1, 'leg_r'), (1, 'leg_l')):
        leg = m.bone(name, body, pivot=(6 * side, 15, 1))
        x0 = -10 if side < 0 else 2
        m.box(leg, (x0, 3, -3), (8, 12, 8), stone(0.4, seed=20 + side))
        m.box(leg, (x0 - 1, 0, -5), (10, 4, 10), stone(0.2, DEEP, seed=22 + side))
        for k in range(3):
            m.box(leg, (x0 - 0.5 + k * 3.5, 0, -7), (3, 3, 2), stone(0, cell=2.5, seed=24))
    # 오른팔: 거대한 팔 (몸통만 한 바위 주먹이 땅에 닿음), 이끼 처마 + 덩굴
    arm = m.bone('arm_r', chest, pivot=(-16, 34, 1), rot=(0, 0, -5))
    m.box(arm, (-30, 28, -8), (16, 10, 17), stone(3.0, seed=30))
    m.box(arm, (-31, 37, -9), (18, 1, 19), moss_slab)
    m.box(arm, (-27, 17, -4), (10, 12, 10), stone(0.5, seed=31))
    m.box(arm, (-29, 6, -6), (13, 12, 13), stone(0.7, seed=32))
    m.box(arm, (-31, 0, -9), (17, 9, 17), stone(1.2, seed=33))
    for i, (x, y, z, size) in enumerate(((-30, 31, -8.2, 6), (-23, 32, -8.5, 5), (-28, 12, -6.7, 5))):
        m.cbox(arm, x, y, z, (size, 3, 3), stone(1.4, cell=3.0, seed=61 + i))
    for k in range(4):
        m.box(arm, (-30 + k * 4, 1, -10), (3, 5, 1), stone(0, cell=2.5, seed=34))
    for i, (y, z, h, r) in enumerate([(12, -7, 5, (-30, 0, 15)), (9, 2, 4, (25, 0, 20))]):
        b = m.bone(f'arm_r_crystal_{i}', arm, pivot=(-28, y, z), rot=r)
        m.box(b, (-29, y, z - 1), (2, h, 2), crystal)
    for x, z, h in [(-31, -9, 9), (-27, -9, 5), (-20, -9, 7), (-31, 2, 6), (-14, 6, 8)]:
        m.box(arm, (x, 37 - h, z), (1, h, 1), vine)
    # 왼팔: 수정이 돋은 팔
    arm = m.bone('arm_l', chest, pivot=(15, 34, 1), rot=(0, 0, 6))
    m.box(arm, (12, 29, -5), (10, 6, 11), stone(2.0, seed=40))
    m.box(arm, (13, 20, -3), (7, 12, 7), stone(0.4, seed=41))
    m.box(arm, (12, 11, -4), (9, 10, 9), stone(0.4, seed=42))
    m.box(arm, (11, 1, -5), (11, 10, 11), stone(0.5, seed=43))
    for i, (y, z, h, r) in enumerate([(15, -1, 6, (0, 0, -40)), (19, 2, 4, (20, 0, -55)), (12, 3, 3, (-15, 0, -35))]):
        b = m.bone(f'arm_crystal_{i}', arm, pivot=(21, y, z), rot=r)
        m.box(b, (20, y, z - 1), (2, h, 2), crystal)
    return m
