from pathlib import Path
import sys
here=Path(__file__).resolve().parent
prior=here.parent/'20261219T0244Z-university'
sys.path.insert(0,str(prior))
from wave import *
from geo import pix as unused
def load(f):return json.loads((here/f).read_text())
def record(f,obj):
    content=json.dumps(obj,indent=1,default=lambda z:z.tolist(),allow_nan=False)+'\n'
    path=here/f
    if path.exists():assert content==path.read_text(),f
    else:path.write_text(content)
if __name__=='__main__':
    r=cache['scan']('02629_01_1901-0048')
    meta={'48':dict(source=r['scan'],sha256=r['sha256'])}
    with Image.open(r['path']) as im:
        im.thumbnail((2400,3000),Image.Resampling.LANCZOS)
        meta['48']['work']=im.size
        im.save('/tmp/u48.png');im.thumbnail((640,760));im.save('/tmp/u48.jpg')
    # Same registration as the frozen trials, just extend south.
    bbox=[-93.6366,41.5960,-93.6251,41.5991]
    u=ne['parcelQuery'].split('?')[0]+'?'+urlencode(dict(geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,where='1=1',spatialRel='esriSpatialRelIntersects',f='json'))
    ids,meta['ids']=get(u+'&returnIdsOnly=true')
    g,meta['parcels']=get(u+'&outFields=OBJECTID&returnGeometry=true')
    assert sorted(ids['objectIds'])==sorted(f['attributes']['OBJECTID'] for f in g['features']) and g['spatialReference']['wkid']==4326 and not g.get('exceededTransferLimit')
    print(len(g['features']))
    record('south.json',meta)
