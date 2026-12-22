"""Compare same-side historical returns and selected static feature envelopes."""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon, box

sys.path.insert(0, 'scripts')
from lab_coordinates import grid_xy, viewer_web

scratch = Path(sys.argv[1])
scores = json.loads((scratch / 'scores.json').read_text())
records = scores['records']
baseline = json.loads(Path('data/baseline-1901.json').read_text())['sheets']
baseline = {s['id'] + ':' + s.get('part', ''): s for s in baseline}
witnesses = {}
for label in ('190', '195a', '198a'):
    source = json.loads((scratch / f'{label}-witness.json').read_text())
    exact = baseline[source['key']]
    witnesses[label] = dict(source=source, mask=exact.get('k'),
                            models={'original': {'anchors': source['anchors']}})


# Approximate edge-frame pixels on the unrotated full-scan previews.
ties = [
    ('Buchanan/Pennsylvania northwest', '196', [865, 1445], '190', [1140, 181]),
    ('Buchanan/E 7th northeast', '196', [328, 1464], '190', [603, 193]),
    ('East North/E 7th northeast', '196', [315, 90], '198a', [507, 1539]),
    ('Fremont/Pennsylvania southeast', '196', [969, 988], '191', [302, 148]),
    ('Filmore/E Center northwest', '196', [1262, 526], '199', [231, 1415]),
    ('Fremont/E 9th southeast', '191', [1105, 154], '192', [493, 550]),
    ('Buchanan/E 9th northwest', '192', [296, 983], '191', [1026, 625]),
    ('Fremont/E 12th southeast', '192', [1284, 614], '193', [78, 609]),
    ('Buchanan/E 12th southeast', '192', [1284, 1103], '193', [77, 1103]),
    ('Hubbell/E 9th northeast', '199', [729, 132], '201', [740, 1415]),
    ('Hubbell/E 13th northeast', '200', [586, 244], '202', [568, 1344]),
    ('Filmore/E 13th southwest', '200', [538, 1284], '193', [452, 117]),
]
boxes = [
    ('191', 'Small Street east-end dwelling', [977, 1400, 1017, 1494]),
    ('191', 'Fremont southeast corner drugstore', [890, 155, 917, 201]),
    ('191', 'E 9th dwelling under east mask', [973, 222, 1025, 270]),
    ('192', 'Filmore/E Center block westerly dwelling', [222, 74, 280, 120]),
    ('192', 'Filmore south-side dwelling near E 12th', [1132, 136, 1168, 208]),
]


def static_mask(record):
    return Polygon(record['mask']).intersection(box(0, 0, 1, 1)) if record['mask'] else box(0, 0, 1, 1)


def observe(label, px):
    record = (records | witnesses)[label]
    uv = np.array(px) / record['source']['previewSize']
    grid = {name: grid_xy(viewer_web(model['anchors'], uv))
            for name, model in record['models'].items()}
    return dict(key=record['source']['key'], px=px, uv=uv.tolist(),
                staticVisible=static_mask(record).covers(Point(uv))), grid


results = []
for name, left, l_px, right, r_px in ties:
    a, ga = observe(left, l_px)
    b, gb = observe(right, r_px)
    scenarios = [('original', 'original')]
    scenarios += [(model, 'original') for model in ga if model != 'original']
    scenarios += [('original', model) for model in gb if model != 'original']
    comparisons = []
    for am, bm in scenarios:
        delta = gb[bm] - ga[am]
        comparisons.append(dict(leftModel=am, rightModel=bm, metres=float(np.linalg.norm(delta)),
                                signedGridMetres=delta.tolist()))
    results.append(dict(feature=name, left=a, right=b, comparisons=comparisons))
    print(name, a['staticVisible'], b['staticVisible'],
          ' '.join(f"{c['leftModel']}/{c['rightModel']} {c['metres']:.2f}" for c in comparisons))

coverage = []
for label, feature, envelope in boxes:
    record = (records | witnesses)[label]
    uv = (np.array(envelope).reshape(2, 2) / record['source']['previewSize']).ravel()
    outline = box(*uv)
    retained = outline.intersection(static_mask(record)).area / outline.area
    coverage.append(dict(key=record['source']['key'], feature=feature, boxPixels=envelope,
                         fractionOfApproximateBoxRetained=retained))
    print(label, feature, f'{retained:.1%}')
excluded = dict(feature='Tentative East North/Pennsylvania northwest',
                points={'196': [864, 88], '198a': [1238, 1534]},
                reason='196 pick falls on an interior stretch of the north border line; a matching Pennsylvania return is unconfirmed.')
scores.update(seams=results, excludedSeam=excluded, witnesses=witnesses, staticCoverageProxies=coverage)
(Path(__file__).parent / 'observations.json').write_text(json.dumps(scores, indent=2) + '\n')
