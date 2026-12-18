"""Read-only probes of original scan edges and neighboring static coverage."""
from pathlib import Path
import json,sys,runpy,numpy as np
from PIL import Image
from shapely.geometry import Point,Polygon
sys.path.insert(0,'scripts')
import lab_coordinates as c
cache=runpy.run_path('scripts/lab-cache.py')
s=json.load(open('data/baseline-1901.json'))['sheets']
def label(x): return str(int(x['id'][-4:]))+x.get('part','')
s={label(x):x for x in s}
polys={k:Polygon(c.grid_xy(c.viewer_web(x['a'],x.get('k',[[0,0],[0,1],[1,1],[1,0]])))) for k,x in s.items()}
targets={'73':[(.022,.19),(.039,.21),(.01,.17)],'63':[(.5,.023),(.99,.38),(.5,.98)]}
for n,points in targets.items():
    for uv in points:
        p=Point(c.grid_xy(c.viewer_web(s[n]['a'],uv)))
        print(n,uv,sorted((round(p.distance(poly),2),k) for k,poly in polys.items() if k!=n)[:2])
for n in ['73','63','64n','69','79']:
    x=s[n]
    hit=cache['scan'](x['id'])
    with Image.open(hit['path']) as im:
        print(n,im.size,hit['sha256'][:12])
        if n=='73':
            im.crop((0,int(.13*im.height),int(.075*im.width),int(.265*im.height))).resize((225,465)).save(cache['ROOT']/'verify-45457/house.png')
        im.thumbnail((720,830))
        im.save(cache['ROOT']/f'verify-45457/{n}.jpg',quality=90)
