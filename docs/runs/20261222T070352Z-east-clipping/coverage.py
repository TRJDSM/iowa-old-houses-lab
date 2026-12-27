"""Measure bounded review-only panel masks and replay the actual SCV/PBX renderer."""
import hashlib
import json
import sys
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from shapely.geometry import Polygon, box

sys.path.insert(0, 'scripts')
from feature_clip import measure
from lab_coordinates import WEB, viewer_web
from render_coverage import REQUEST, SIZES, Responses, run_browser

RUN = Path(__file__).resolve().parent
SCRATCH = Path(sys.argv[1])
PREVIOUS = SCRATCH.parent / '20261222T062644Z-east-residential'
BASE = {str(int(s['id'].split('-')[-1])) + s.get('part', ''): s
        for s in json.loads(Path('data/baseline-1901.json').read_text())['sheets']}
PIXEL_MASKS = {
    '191': [(247, 95), (1074, 95), (1082, 1556), (247, 1556)],
    '192': [(198, 44), (550, 132), (608, 48), (801, 85), (1241, 87),
            (1241, 1552), (198, 1552), (474, 508), (112, 411)],
}
FEATURES = {
    '191': [('Small Street east-end dwelling', [977, 1400, 1017, 1494]),
            ('Fremont corner drugstore', [890, 155, 917, 201]),
            ('E 9th dwelling with rear addition', [973, 222, 1025, 270]),
            ('Small Street interior dwelling', [555, 1414, 604, 1477]),
            ('E 9th rear court outbuilding', [950, 935, 1019, 971])],
    '192': [('Filmore/E Center west dwelling', [222, 74, 280, 120]),
            ('Filmore near E 12th dwelling', [1132, 136, 1168, 208]),
            ('Filmore public corner row', [626, 96, 686, 139]),
            ('E 9th western rear shed', [423, 249, 461, 285]),
            ('Interior E 11th dwelling', [831, 1134, 868, 1191])],
}
MASKS = {}
PROBES = {}
limits = {}
for n, rows in FEATURES.items():
    source = json.loads((PREVIOUS / f'{n}-source.json').read_text())
    size = np.asarray(source['previewSize'])
    ring = (np.asarray(PIXEL_MASKS[n]) / size).tolist()
    assert Polygon(ring).is_valid
    MASKS[source['key']] = ring
    changed = {**BASE[n], 'k': ring}
    PROBES[n] = []
    limits[n] = dict(source=source, maskBefore=BASE[n]['k'], maskAfter=ring, features=[])
    for name, region in rows:
        uv = np.array(region).reshape(2,2)/size
        coords = list(box(*uv.ravel()).exterior.coords)
        spec = dict(key=source['key'], owner=n, feature=name, region='full',
                    frame='full-source-uv', provenance='Unrotated archival scan preview; same physical feature through both masks',
                    uncertainty='Approximate ink envelope. Partial pixels and ink attribution vary with resampling.',
                    geometry=dict(type='Polygon', coordinates=[coords]))
        limits[n]['features'].append(dict(feature=name, original=measure(spec, BASE[n], {})['static'],
                                           trial=measure(spec, changed, {})['static'], spec=spec))
        PROBES[n].append(spec)
        assert limits[n]['features'][-1]['trial']['status'] == 'fully retained'
(RUN / 'coverage-static.json').write_text(json.dumps(limits, indent=2) + '\n')
(RUN / 'revised-masks.json').write_text(json.dumps(MASKS, separators=(',', ':')) + '\n')
if len(sys.argv) <= 2:
    sys.exit(0)

class CachedDerivatives(Responses):
    def __init__(self, layers):
        self.payloads, self.records, self.sources = {}, {}, {}
        self.layers = layers
        for n, layer in layers.items():
            source = json.loads((PREVIOUS / f'{n}-source.json').read_text())
            for path in (Path.home()/'oih-cache').glob('*.json.meta'):
                m = json.loads(path.read_text())
                if m['sha256'] == source['sha256']:
                    original = path.with_suffix('').with_suffix('.jp2')
                    if not original.exists():
                        continue
                    assert hashlib.sha256(original.read_bytes()).hexdigest() == m['sha256']
                    with Image.open(original) as image:
                        assert list(image.size) == source['originalSize']
                        high = image.resize((2400, round(image.height * 2400 / image.width)),
                                            Image.Resampling.LANCZOS).convert('RGB')
                    self.sources[n] = high, source
                    break
            assert n in self.sources, (n, layer)

    def get(self, key):
        if key in self.payloads:
            return self.payloads[key]
        match = REQUEST.fullmatch(key)
        if match is None:
            return None
        n, width = match.groups()
        width = int(width)
        if n not in self.sources or not 150 <= width <= 2400:
            return None
        high, source = self.sources[n]
        size = (width, round(width * high.height / high.width))
        thumb = high.resize(size, Image.Resampling.LANCZOS)
        payload = BytesIO()
        thumb.save(payload, 'JPEG', quality=92, subsampling=0)
        self.add(key, payload.getvalue(), size, 'Verified full JP2 → 2400px → requested width; JPEG quality 92', source['key'], source['sha256'])
        return self.payloads[key]

n = sys.argv[2]
sheets = {label: {'key': s['id']+':', 'a':s['a'], 'k':s.get('k')} for label,s in BASE.items()
          if label in ('191','192','193')}
# The review layer has the two trial subjects and the adjoining approved Sheet 193.
def center(label, xy):
    size = limits[label]['source']['previewSize']
    web = viewer_web(sheets[label]['a'], np.asarray(xy)/size)
    return list(reversed(WEB.transform(*web, direction='INVERSE')))

detail = len(sys.argv)>3 and sys.argv[3]=='detail'
where = ([994, 1436] if n == '191' else [250, 96]) if detail else ([953, 1200] if n == '191' else [825, 245])
other = [994, 244] if n == '191' else [1147, 170]
spec = dict(case='east-residential', configurations=SIZES, center=center(n, where),
            west_center=center(n, other), window='margin', geometric_coverage=None,
            layers=sheets, features=PROBES[n], variants={'restored':{
                label:{'k': MASKS[info['key']]} for label,info in sheets.items() if info['key'] in MASKS}},
            configs=[[w,h,d,[a,b,a]] for w,h,d in SIZES for a,b in ((17,20),(20,17))])
assets = {f'leaflet.{ext}':(Path.home()/'oih-cache/verify-45457'/f'leaflet.{ext}').read_bytes()
          for ext in ('js','css')}
html = Path('review.html').read_text()
renderer = html[html.index('const SCV='):html.index('window.SHEETS_=')]
out = SCRATCH / (('safari-detail-' if detail else 'safari-replay-')+n)
out.mkdir()
responses = CachedDerivatives(sheets)
states, errors, elapsed = run_browser(spec, assets, responses, out, renderer,
                                      Path('scripts/render_coverage.js').read_text(), 8*1024**3)
outcome = dict(n=n, states=states, errors=errors, seconds=elapsed,
               responses=responses.records, renderer_sha256=hashlib.sha256(renderer.encode()).hexdigest())
(out/'results.json').write_text(json.dumps(outcome, separators=(',', ':'))+'\n')
print(n, len(states), errors, elapsed, flush=True)
