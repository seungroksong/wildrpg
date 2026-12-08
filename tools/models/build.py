"""모델 전부(또는 이름 준 것만) 만들기: python build.py [이름...]
→ src/main/resources/assets/wildrpg/voxel/<이름>.json, textures/entity/voxel/<이름>(_glow).png, design/models/<묶음>/<이름>.png
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'models'))

names = sys.argv[1:] or sorted(f[:-3] for f in os.listdir(os.path.join(HERE, 'models')) if f.endswith('.py'))
for n in names:
    m = importlib.import_module(n).build()
    m.paint()
    m.export()
    out = m.preview()
    glow = m.glow_ratio()
    print(f'{n}: {len(m.cubes())} cubes, tex {m.tex_w}x{m.tex_h}, glow {glow:.1%} -> {os.path.relpath(out, os.path.join(HERE, "..", ".."))}')
    # 눈 몇 픽셀뿐인 얼굴 꾸미기처럼 원래 전부 빛나는 건 glow_exempt 로 뺌 (플레이어 얼굴 전체로 보면 15% 이하)
    assert glow <= 0.15 or getattr(m, 'glow_exempt', False), f'{n}: 발광이 15% 넘음'
