"""Record historical ties, static overlap and sampled feature coverage."""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon, box

sys.path.insert(0,'scripts')
from lab_clipping import footprint
from lab_coordinates import grid_xy, viewer_web
from feature_clip import stage

run=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
prior=scratch.parent/'20261222T062644Z-east-residential'
masks=json.loads((run/'revised-masks.json').read_text())
baseline={s['id']+':'+s.get('part',''):s for s in json.loads(Path('data/baseline-1901.json').read_text())['sheets']}
tracker={e['key']:e for e in json.loads(Path('data/placement-tracker.json').read_text())['entries']}
labels=('182','183','184','191','192','193','194','195a','196','197a','197b','198a','198b','199','200','201','202','203','204')
assets={}
for label in labels:
    source=scratch/f'{label}-source.json'
    if not source.exists():
        source=prior/source.name
    assets[label]=json.loads(source.read_text())

def shape(key, proposed):
    mask=masks.get(key,baseline[key].get('k')) if proposed else baseline[key].get('k')
    return footprint(mask)

def projected(key, geometry):
    return Polygon(grid_xy(viewer_web(tracker[key]['currentAnchors'], list(geometry.exterior.coords))))

def locate(label,px):
    s=assets[label]
    key=s['key']
    uv=np.asarray(px)/s['previewSize']
    coordinate=grid_xy(viewer_web(tracker[key]['currentAnchors'],uv))
    return dict(key=key,px=px,uv=uv.tolist(),grid=coordinate.tolist(),
                before=shape(key,False).covers(Point(uv)),after=shape(key,True).covers(Point(uv)))

pairs=[
    ('Fremont/E 9th southeast', '191', [1105,154], '192', [493,550], 'same historic corner; 191 is a margin outline'),
    ('Buchanan/E 9th northwest', '192', [296,983], '191', [1026,625], 'same historic corner; 192 is a margin outline'),
    ('Fremont/E 12th southeast','192',[1284,614],'193',[78,609],'same historic corner; 192 is a margin outline'),
    ('Buchanan/E 12th southeast','192',[1284,1103],'193',[77,1103],'same historic corner; 192 is a margin outline'),
    ('Pennsylvania/Washington centerline','197a',[728,789],'203',[54,350],'exploratory comparison of east and west alignments, which may be offset historical intersections'),
    ('Pennsylvania/rail center crossing','197b',[757,560],'203',[63,1173],'exploratory comparison of two printed railroad crossings; same track identity unconfirmed'),
    ('River View/Pennsylvania southwest','197b',[690,1482],'198a',[1235,43],'197b margin outline and occupied 198a corner'),
    ('Polk/E 9th northwest','203',[648,1495],'201',[646,175],'201 margin outline'),
    ('Polk/E 9th northeast','203',[746,1495],'201',[745,176],'201 margin outline'),
    ('Polk/E 13th northeast','204',[585,1483],'202',[570,102],'202 margin outline'),
    ('Polk/E 12th northeast','204',[114,1486],'202',[102,99],'202 margin outline'),
    ('East 12th at the railroad','203',[1294,1177],'204',[76,1169],'approximate rail centerline'),
]
ties=[]
for name,left,lpx,right,rpx,basis in pairs:
    a,b=locate(left,lpx),locate(right,rpx)
    delta=np.array(b['grid'])-a['grid']
    ties.append(dict(feature=name,left=a,right=b,basis=basis,signedGridMetres=delta.tolist(),
                     metres=float(np.linalg.norm(delta))))
    print(name,round(ties[-1]['metres'],2),a['after'],b['after'])

candidate_labels=['191','192','197a','197b','198b','203','204']
visible=[key for key,e in tracker.items() if e['status']=='approved'] + [assets[label]['key'] for label in candidate_labels]
geometries={key:projected(key,shape(key,True)) for key in visible}
overlaps={}
for label in candidate_labels:
    key=assets[label]['key']
    area=geometries[key]
    overlap=[dict(key=other, areaM2=area.intersection(ref).area) for other,ref in geometries.items()
             if key!=other and area.intersects(ref) and area.intersection(ref).area>1]
    overlaps[label]=sorted(overlap,key=lambda r:-r['areaM2'])
    print(label,[(o['key'].split('-')[-1],round(o['areaM2'])) for o in overlaps[label]])
losses={}
for label,features in {'194': [('E 15th dwelling at east edge',[1274,1103,1317,1186]),
                               ('E 15th small eastern outbuilding',[1315,1204,1337,1271]),
                               ('E 15th southeastern dwelling',[1297,1418,1333,1464])],
                       '198b':[('Capitol District Public School',[112,216,191,300])],
                       '204':[('Pleasant Corner/Capitol Park Public School',[341,1250,478,1342])],
                       '197a':[('Ice works',[77,144,294,365]),('Brick residence by ravine',[195,1150,274,1237])],
                       '197b':[('River View brick residence',[491,1269,592,1354])],
                       }.items():
    key=assets[label]['key']
    size=np.asarray(assets[label]['previewSize'])
    losses[label]=[dict(feature=name,boxPx=coords,**stage(box(*(np.asarray(coords).reshape(2,2)/size).ravel()),shape(key,True)))
                   for name,coords in features]
(run/'joins-and-footprints.json').write_text(json.dumps(dict(assets=assets,ties=ties,
                     reviewFootprintOverlapsM2=overlaps,sampledFeatureEnvelopes=losses),indent=2)+'\n')
