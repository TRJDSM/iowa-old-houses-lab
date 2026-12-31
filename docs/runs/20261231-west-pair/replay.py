"""Offline numerical check, no private images required."""
import json
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2] / 'scripts'))
from lab_fast_check import CORNERS, encode, grid, rmse
from lab_transform import fit_similarity

data = json.loads((here / 'pair.json').read_text())
points = data['observations']
size = np.asarray(data['source_dimensions'])
left = np.array([p['px182'] for p in points])
right = np.array([p['px183'] for p in points])
fit, check = (np.array([p['role'] == role for p in points]) for role in ('fit', 'test'))
assert (fit.sum(), check.sum()) == (5, 7)
b = data['trial183']['anchors']
target = grid(b, right / size)
solve = fit_similarity(left[fit] * [1, -1], target[fit])
a = encode(solve.apply(CORNERS * size * [1, -1]))
np.testing.assert_allclose(a, data['trial182']['anchors'], rtol=0, atol=1e-8)
for name, x, y in [('both_original', data['original']['182']['a'], data['original']['183']['a']),
                   ('182_pixel_183_affine', a, b)]:
    errors = np.linalg.norm(grid(x, left / size) - grid(y, right / size), axis=1)
    np.testing.assert_allclose(errors, data['models'][name]['residuals_m'], atol=.001)
    print(name, round(rmse(errors[check]), 3), 'm')
L, R = (np.asarray(data[k]['mask']) for k in ('trial182', 'trial183'))
edge = np.linalg.norm(grid(a, L[2:]) - grid(b, R[2:-1][::-1]), axis=1)
assert edge.max() < .001
print('Paired edge matches at all', len(edge), 'vertices before renderer rounding.')
