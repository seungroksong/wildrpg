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
    assert glow <= 0.15, f'{n}: 발광이 15% 넘음'
