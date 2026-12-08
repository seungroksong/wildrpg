"""만년설의 서리 술사 (보스, 소환사 뼈대, 크기 1.8). 공중에 뜬 얼음 결정 망토, 깨진 얼음 왕관, 청백색 눈과 지팡이 끝만 발광."""
from kit import plain, plate, cloth, glow, face, humanoid, R, Scaled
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
    # 얼음 결정 망토: 아래로 갈수록 넓어지는 겹, 밑단은 고드름처럼 찢어짐
    for i, (grow, y0, h) in enumerate([(2, yb - 6, 6), (4, yb - 12, 6), (6, 1, yb - 13)]):
        m.box('body', (-(bw + grow) / 2, y0, -(bd + grow) / 2), (bw + grow, h, bd + grow), cloth(ICE if i % 2 else DEEP, 3 + i, ragged=i == 2, lv=0.3))
    m.box('body', (-bw / 2 - 2, yb + g['bh'] - 3, -bd / 2 - 1), (bw + 4, 3, bd + 2), plate(SHINE, 4))
    # 두건 + 깨진 얼음 왕관
    hs, top = g['hs'], g['top']
    m.box('head', (-hs / 2 - 1, top - 3, -hs / 2 - 1), (hs + 2, 4, hs + 2), cloth(HOOD, 5))
    for i, (x, z, h) in enumerate([(-4, -5, 5), (-1, -5, 7), (2, -5, 4), (4, -2, 5), (-5, 1, 4), (0, 4, 3), (4, 3, 6)]):
        m.box('head', (x, top, z), (1, h, 1), glow(SHINE, -0.6) if h >= 6 else plain(ICE, 0.8))
    # 지팡이 (오른손) + 끝의 얼음 결정
    ax = -g['ax']
    staff = m.bone('staff', 'arm_r', pivot=(ax, yb + 2, -3))
    m.box(staff, (ax - 1, 2, -6), (2, 40, 2), plate(DEEP, 6, rivet=False))
    m.box(staff, (ax - 2, 41, -7), (4, 6, 4), glow(SHINE))
    for dx, dz in ((-3, -3), (2, -3), (-1, -6), (-1, 0)):
        m.box(staff, (ax + dx, 43, dz - 3), (1, 3, 1), plain(ICE, 1))
    # 둘레를 도는 얼음 조각
    orb = m.bone('orbit', 'body', pivot=(0, yb + 6, 0))
    for i, (x, z) in enumerate([(14, 0), (-14, 0), (0, 14), (0, -14)]):
        m.box(orb, (x - 1, yb + 4 + (i % 2) * 4, z - 1), (2, 4, 2), glow(ICE, -0.3))
    # 보스 실루엣: 등 뒤에 떠 있는 큰 얼음 결정 망토 조각 + 바깥 궤도 큰 결정
    for i, (x, y, h) in enumerate(((-7, 10, 14), (-3, 6, 18), (2, 8, 16), (6, 12, 12))):
        m.box('body', (x, y, bd / 2 + 3 + (i % 2)), (3, h, 2), glow(ICE, -0.7) if i == 1 else plate(SHINE, 20 + i, rivet=False))
    for i, (x, z) in enumerate([(11, 11), (-11, 11), (11, -11), (-11, -11)]):
        m.box(orb, (x - 1.5, yb + 2 + (i % 2) * 3, z - 1.5), (3, 7, 3), plate(SHINE, 30 + i, rivet=False))
    return m0
