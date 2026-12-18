"""Bounded archival and viewer requests for this pair only."""
import json, runpy, sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/'scripts'))
cache = runpy.run_path(str(root/'scripts/lab-cache.py'))
work = cache['ROOT']/'verify-45457'
work.mkdir(exist_ok=True)
entries = json.loads((root/'data/controls/north-screen-01.json').read_text())['entries']
failures = 0
for n in [63, 73]:
    e, = [x for x in entries if x['key'].endswith(f'-00{n}:')]
    original = cache['scan'](e['key'])
    print(n, 'JP2', original['sha256'])
    for w in [150, 200, 900, 1800 if n==63 else 1900, 2400]:
        url = e['source'].replace('/2400,/',f'/{w},/')
        try:
            hit = cache['fetch'](url,'jpg',4)
            with Image.open(hit['path']) as im:
                im.load()
                assert im.width==w and im.format=='JPEG'
                print(n,im.size,hit['sha256'][:10], 'historical match' if hit['sha256']==e['sha256'] else '')
        except Exception as error:
            print(n, w, error)
            failures += 1
            if failures==2:
                sys.exit('Two failures, stop remote requests')
