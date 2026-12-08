"""python build_weapons.py [이름...] → 무기 스킨 모델·텍스처·미리보기 (design/models/weapons/)."""
import importlib
import sys

import wkit

ALL = ['magma_greatsword', 'strawberry_sword', 'void_scythe', 'carrot_trident', 'frost_longbow', 'vine_bow']

if __name__ == '__main__':
    for name in sys.argv[1:] or ALL:
        mod = importlib.import_module(name)
        if hasattr(mod, 'build_stages'):
            stages = mod.build_stages()
            wkit.export(stages[''], stages)
        else:
            wkit.export(mod.build())
        print('ok', name)
