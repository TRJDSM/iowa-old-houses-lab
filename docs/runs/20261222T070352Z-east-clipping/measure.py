"""Replay reviewed cadastral picks with the existing lab alignment models."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from pyproj.enums import TransformDirection
from shapely.geometry import Point, Polygon, box

sys.path.insert(0, 'scripts')
from lab_alignment import error_metrics
from lab_coordinates import GRID, WEB, grid_xy, viewer_web
from lab_transform import fit_least_squares_translation, fit_rigid

RUN = Path(__file__).resolve().parent
SCRATCH = Path(sys.argv[1])
MANIFEST_SHA256 = '7e5bef1ecb94b735f8cc979302da7fd01675f7c44b6e16465b679186dda80c54'
picks = (RUN / 'picks.txt').read_bytes()
assert hashlib.sha256(picks).hexdigest() == MANIFEST_SHA256
sheets = {
    str(int(s['id'].split('-')[-1])) + s.get('part', ''): s
    for s in json.loads(Path('data/baseline-1901.json').read_text())['sheets']
}
tracker = {
    row['key']: row
    for row in json.loads(Path('data/placement-tracker.json').read_text())['entries']
}


def read_scratch(name):
    return json.loads((SCRATCH / name).read_text())


def predict(anchors, uv):
    return grid_xy(viewer_web(anchors, uv))


def encode(grid):
    web = GRID.transform(*grid.T, direction=TransformDirection.INVERSE)
    lon, lat = WEB.transform(*web, direction=TransformDirection.INVERSE)
    return np.column_stack([lat, lon]).tolist()


records = {}
for line in picks.decode().splitlines():
    label, role, feature, historical, approximate_modern = line.split('|')
    s = sheets[label]
    original = read_scratch(f'{label}-source.json')
    row = tracker[original['key']]
    assert row['originalAnchors'] == row['currentAnchors'] == s['a']
    if label not in records:
        records[label] = dict(
            source=original, observations=[], exclusion=[],
            anchorBefore=row['currentAnchors'], crop=s['r'], mask=s.get('k'),
        )
    record = records[label]
    px = np.fromstring(historical, sep=' ')
    approx = np.fromstring(approximate_modern, sep=' ')
    uv = px / original['previewSize']
    vertices = [
        (float(np.linalg.norm(np.array(pos) - approx)), ring['id'], ll)
        for ring in read_scratch(f'{label}-rings.json')
        for pos, ll in zip(ring['px'], ring['lonlat'])
    ]
    offset, parcel, lonlat = min(vertices)
    if offset > 8:
        record['exclusion'].append(dict(feature=feature, reason='No matching parcel vertex within 8 preview px of annotated reference point', point=approx.tolist(), nearestPx=offset))
        continue
    mask = Polygon(s['k']).intersection(box(0, 0, 1, 1)) if s.get('k') else box(0, 0, 1, 1)
    visible = mask.covers(Point(uv))
    target = grid_xy(WEB.transform(*lonlat))
    record['observations'].append(dict(
        feature=feature, role=role, sourcePx=px.tolist(), uv=uv.tolist(),
        targetParcel=parcel, targetLonLat=lonlat, targetGrid=target.tolist(),
        targetPickOffsetPx=offset, staticVisible=visible,
    ))


def score(rows, anchors):
    residual = predict(anchors, [r['uv'] for r in rows]) - [r['targetGrid'] for r in rows]
    norms = np.linalg.norm(residual, axis=1)
    return dict(metrics=error_metrics(norms), residuals=[
        dict(feature=r['feature'], signedGridMetres=vector.tolist(), metres=float(norm))
        for r, vector, norm in zip(rows, residual, norms)
    ])


for label, record in records.items():
    visible = [row for row in record['observations'] if row['staticVisible']]
    fit = [row for row in visible if row['role'] == 'fit']
    held = [row for row in visible if row['role'] == 'check']
    if len(fit) < 2 or not held:
        record['fitFailure'] = 'Insufficient named visible fit or withheld controls'
        print(label, len(fit), len(held), record['exclusion'])
        continue
    repeated = set(r['targetParcel'] for r in fit) & set(r['targetParcel'] for r in held)
    record['parcelsSharedAcrossRoles'] = sorted(repeated)
    anchors = record['anchorBefore']
    src = predict(anchors, [r['uv'] for r in fit])
    dest = np.array([r['targetGrid'] for r in fit])
    anchor_grid = predict(anchors, [[0, 0], [1, 0], [0, 1]])
    models = {'original': None, 'translation': fit_least_squares_translation(src, dest)}
    try:
        models['rigid'] = fit_rigid(src, dest)
    except ValueError as failure:
        record['rigidFailure'] = str(failure)
    record['models'] = {}
    for name, model in models.items():
        state = anchors if model is None else encode(model.apply(anchor_grid))
        record['models'][name] = dict(
            anchors=state, fit=score(fit, state), check=score(held, state),
            outsideMask=score([r for r in record['observations'] if not r['staticVisible']], state)
            if len(visible) != len(record['observations']) else None,
            transform=model.parameters() if model else None,
        )
        if model is not None and len(fit) >= 3:
            solve = fit_rigid if name == 'rigid' else fit_least_squares_translation
            leave_one_out = []
            for i, row in enumerate(fit):
                try:
                    shifted = solve(np.delete(src, i, 0), np.delete(dest, i, 0)).apply(anchor_grid)
                    span = float(np.linalg.norm(shifted - model.apply(anchor_grid), axis=1).max())
                    leave_one_out.append(dict(feature=row['feature'], maxAnchorDifferenceM=span))
                except ValueError as failure:
                    leave_one_out.append(dict(feature=row['feature'], failure=str(failure)))
            record['models'][name]['leaveOneOut'] = leave_one_out
    print(label, [(name, {role: {k: round(v, 2) if isinstance(v, float) else v for k, v in result[role]['metrics'].items()}
                          for role in ('fit', 'check')})
                  for name, result in record['models'].items()])
out = dict(manifestSha256=MANIFEST_SHA256, reference=read_scratch('parcels.json')['provenance'],
           frame='NAD83 / UTM 15N grid metres', records=records)
(RUN / 'screen-observations.json').write_text(json.dumps(out, indent=2) + '\n')
