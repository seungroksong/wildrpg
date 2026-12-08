"""만년설의 서리 술사 (보스, 소환사 뼈대, 크기 1.8). 공중에 뜬 얼음 결정 망토, 깨진 얼음 왕관, 청백색 눈과 지팡이 끝만 발광."""
from kit import plain, plate, cloth, glow, face, humanoid, trim, Scaled
from vox import Model

ICE = '#7fb2dc'
DEEP = '#33558f'
HOOD = '#22325a'
SHINE = '#d8f3ff'


def build():
    m0 = Model('frost_lich', 'bosses', seed=11, scale=1 / 1.8)
    m = Scaled(m0, 1.8 / 1.3)  # 보스 크기를 1.3→1.8 로 키움: 픽셀 수를 늘려 도트 크기 유지
    g = humanoid(m, 36, {'head': face(plain(HOOD), [(1, 4, 2, 1, SHINE, True)]), 'body': plate(ICE, 1),
                         'arm': cloth(DEEP, 2), 'leg': None}, wide=1.05, legs=False, y0=4)
    yb, bw, bd = g['yb'], g['bw'], g['bd']
    m.box('body', (-bw / 2, yb - 5, -bd / 2 + .2), (bw, 6, bd), cloth(HOOD, 3))
    for i, (x, y, z, w, h, tilt) in enumerate((
        (-5.5, 6, -2.5, 3, 15, -13), (-2.5, 2, -4.4, 3, 15, -8),
        (1, 4, -3.5, 4, 14, 7), (5, 6, -2, 3, 15, 13),
    )):
        skirt = m.bone(f'ice_fall_{i}', 'body', pivot=(x, yb + 2, z), rot=(-6, 0, tilt))
        m.box(skirt, (x - w / 2, y + 2, z), (w, h, 2), trim(plate(ICE if i % 2 else DEEP, 4 + i, rivet=False), '#95c2da', top=False))
        m.box(skirt, (x - .5, y, z + .35), (1, 3, 1), plain(SHINE, .02))
    m.box('body', (-bw / 2 - 2, yb + g['bh'] - 3, -bd / 2 - 1), (bw + 4, 3, bd + 2), plate('#729bc7', 10))
    for side, name in ((-1, 'r'), (1, 'l')):
        x = side * g['ax']
        shoulder = m.bone(f'ice_guard_{name}', f'arm_{name}', (x, yb + g['bh'] - 3, 0), (0, 0, -17 * side))
        m.box(shoulder, (x - 3.5, yb + g['bh'] - 4, -3.75), (7, 4, 7), plate(DEEP, 11, rivet=False))
        m.box(shoulder, (x - 2, yb + g['bh'] - 1, -2.5), (4, 5, 4), plate(ICE, 12, rivet=False))
        m.box(shoulder, (x - .5, yb + g['bh'] + 3.7, -1.5), (2, 3, 2), plain(SHINE, .4))
    # 두건 + 깨진 얼음 왕관
    hs, top = g['hs'], g['top']
    m.box('head', (-hs / 2 - 1, top - 3, -hs / 2 - 1), (hs + 2, 4, hs + 2), cloth(HOOD, 5))
    for i, (x, z, h) in enumerate([(-4, -5, 5), (-1, -5, 7), (2, -5, 4), (4, -2, 5), (-5, 1, 4), (0, 4, 3), (4, 3, 6)]):
        shard = m.bone(f'crown_shard_{i}', 'head', (x, top, z), (7, 0, -x * 5))
        m.box(shard, (x - .65, top, z - .5), (2, h - 2, 2), plate(ICE, 14 + i, rivet=False))
        m.box(shard, (x - .1, top + h - 2.25, z - .12), (1, 3, 1), plain(SHINE, .5))
    # 지팡이 (오른손) + 끝의 얼음 결정
    ax = -g['ax']
    staff = m.bone('staff', 'arm_r', pivot=(ax, yb + 2, -3))
    m.box(staff, (ax - 1, 2, -6), (2, 40, 2), plate(DEEP, 6, rivet=False))
    m.box(staff, (ax - 2.5, 40, -7.5), (5, 2, 5), plate(DEEP, 24, rivet=False))
    m.box(staff, (ax - 1.5, 42, -6.5), (3, 5, 3), glow(SHINE, .25))
    m.box(staff, (ax - .65, 46.75, -5.9), (2, 3, 2), plain(ICE, .5))
    for dx, dz in ((-3, -3), (2, -3), (-1, -6), (-1, 0)):
        m.box(staff, (ax + dx, 43, dz - 3), (1, 3, 1), plain(ICE, 1))
    # 둘레를 도는 얼음 조각
    orb = m.bone('orbit', 'body', pivot=(0, yb + 6, 0))
    for i, (x, z) in enumerate([(14, 0), (-14, 0), (0, 14), (0, -14)]):
        m.box(orb, (x - 1, yb + 4 + (i % 2) * 4, z - 1), (2, 4, 2), glow(ICE, -0.3))
    # 보스 실루엣: 등 뒤에 떠 있는 큰 얼음 결정 망토 조각 + 바깥 궤도 큰 결정
    for i, (x, y, h) in enumerate(((-7, 10, 14), (-3, 6, 18), (2, 8, 16), (6, 12, 12))):
        z = bd / 2 + 3 + i % 2
        fall = m.bone(f'back_icicle_{i}', 'body', (x, y + h, z), (12 + i * 4, 0, x * 2))
        m.box(fall, (x - 1.5, y + 3, z), (4, h - 3, 2), plate(ICE, 26 + i, rivet=False))
        m.box(fall, (x - .75, y, z + .35), (2, 4, 1), plain(SHINE, .15))
    for i, (x, z) in enumerate([(11, 11), (-11, 11), (11, -11), (-11, -11)]):
        m.box(orb, (x - 1.5, yb + 2 + (i % 2) * 3, z - 1.5), (3, 7, 3), plate(SHINE, 30 + i, rivet=False))
    return m0
