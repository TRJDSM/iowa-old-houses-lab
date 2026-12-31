"""Compare unchanged 1901 trials against same-side corners in the displayed 1957 mosaic."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[2]
sys.path.insert(0, str(root / 'scripts'))
from lab_fast_check import GRID, WEB, grid, rmse

pair = json.loads((here.parent / '20261231-west-pair/pair.json').read_text())
with (here / 'corners.csv').open() as f:
    rows = list(csv.DictReader(f))
assert len({r['feature'] for r in rows}) == 31
# Upper left of visible 256 CSS-pixel WebMercatorQuad tile, independent of encoded resolution.
origins = {'north': (553, 484), 'south': (454, 232)}
def mosaic(r):
    pixel = np.array([float(r['x1957']), float(r['y1957'])]) - origins[r['view']]
    unit = (np.array([62909, 97708]) + pixel / 256) / 2**18
    return GRID.transform(*((unit - .5) * np.array([1., -1.]) * 2 * np.pi * 6378137))

def error(v):
    return float(rmse(np.linalg.norm(v, axis=1)))

for n, expected in [('182', (21, 16.10, 5.16, 2.25, 8.81)), ('183', (19, 11.04, 3.89, 2.32, 10.25))]:
    subset = [r for r in rows if r['sheet'] == n]
    target = np.array([mosaic(r) for r in subset])
    source = np.array([[float(r['x1901']), float(r['y1901'])] for r in subset]) / pair['source_dimensions']
    before = grid(pair['original'][n]['a'], source) - target
    after = grid(pair['trial' + n]['anchors'], source) - target
    assert (np.linalg.norm(after, axis=1) < np.linalg.norm(before, axis=1)).all()
    southern = after[['/Lyon' in r['feature'] or '/Des Moines' in r['feature'] for r in subset]]
    small = after[['/Small' in r['feature'] for r in subset]]
    values = [len(subset), error(before), error(after), error(southern), error(southern - [0., 8.5])]
    np.testing.assert_allclose(values, expected, atol=.005)
    print(n, 'N, original, paired, south group, south group after shift:', np.round(values, 2))
    print('Small St, paired then shifted:', np.round([error(small), error(small - [0., 8.5])], 2))

entries = json.loads((root / 'data/controls/east-screen-02.json').read_text())['entries']
entry = next(e for e in entries if e['key'] == pair['original']['183']['id'] + ':')
holds = [p for p in entry['observations'] if p['role'] == 'holdout']
assert len(holds) == 11
xy = np.array([GRID.transform(*WEB.transform(*p['lonLat'])) for p in holds])
v = grid(pair['trial183']['anchors'], [p['uv'] for p in holds]) - xy
scores = [error(v), error(v - [0., 8.5])]
np.testing.assert_allclose(scores, [.87, 9.19], atol=.005)
print('183 parcel checks, paired then shifted:', np.round(scores, 2))
