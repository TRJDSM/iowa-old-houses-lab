"""Inventory-checked local reading copies. Never use the key as a crop mask."""
import sys,runpy
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]/'scripts'))
cache=runpy.run_path(str(D.parents[2]/'scripts/lab-cache.py'))
if __name__=='__main__':
    cache['guard'](64000000)
    for v in [1,2]:
        for code in ['0000','ind1']:
            s=cache['scan'](f'02629_0{v}_1901-{code}')
            print(s['member'],s['sha256'][:12])
            with Image.open(s['path']) as im:
                im.thumbnail((3600,4400))
                im.save(f'/tmp/atlas-{v}-{code}.jpg',quality=94)
                im.thumbnail((800 if v==1 and code=='0000' else 340,940))
                im.save(f'/tmp/key-{v}-{code}.jpg',quality=90)
