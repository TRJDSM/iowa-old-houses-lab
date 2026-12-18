"""Query geometry only. Raw responses stay in the protected lab cache."""
import sys, json, runpy, hashlib
from pathlib import Path
from urllib.parse import urlencode
from PIL import Image
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from lab_coordinates import WEB
cache=runpy.run_path(str(ROOT/'scripts/lab-cache.py'))
old=json.loads((ROOT/'data/controls/north-screen-01.json').read_text())
ne=old['sources']['ne']
def get(url):
    r=cache['fetch'](url,'json',8)
    return json.load(open(r['path'])),dict(url=url,sha256=r['sha256'])
def acquire():
    bbox=[-93.641,41.6029,-93.6298,41.6098]
    a={'bbox4326':bbox}
    for n in (73,63,69,74,79,80,64):
        r=cache['scan']('02629_01_1901-%04d'%n)
        a[str(n)]={k:r[k] for k in ['scan','member','sha256']}
        with Image.open(r['path']) as im:a[str(n)]['size']=im.size
        print(n,im.size)
    url=ne['parcelQuery'].split('?')[0]+'?'+urlencode(dict(geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',outSR=4326,f='json'))
    ids,a['ids']=get(url+'&returnIdsOnly=true')
    print('count',len(ids['objectIds']),ids['objectIdFieldName'])
    assert 0<len(ids['objectIds'])<=2000
    field=ids['objectIdFieldName']
    g,a['parcels']=get(url+'&outFields='+field+'&returnGeometry=true')
    assert not g.get('exceededTransferLimit') and g['spatialReference']['wkid']==4326
    assert sorted(ids['objectIds'])==sorted(f['attributes'][field] for f in g['features'])
    a['parcels'].update(count=len(g['features']),field=field,crs=4326)
    x,y=WEB.transform(*bbox[:2]); X,Y=WEB.transform(*bbox[2:])
    for k,v in ne['aerials'].items():
        url=v['url'].split('?')[0]+'?'+urlencode(dict(bbox=','.join(map(str,[x,y,X,Y])),bboxSR=3857,imageSR=3857,size='2600,%d'%round(2600*(Y-y)/(X-x)),format='jpg',f='json'))
        m,a[k]=get(url)
        assert m['extent']['spatialReference'].get('latestWkid',m['extent']['spatialReference']['wkid'])==3857
        jpg=url.replace('f=json','f=image')
        r=cache['fetch'](jpg,'jpg',8)
        with Image.open(r['path']) as im:
            assert im.size==(m['width'],m['height'])
            im.verify()
        a[k].update(extent=m['extent'],size=im.size,jpeg=jpg,imageSHA=r['sha256'])
        print(k,im.size)
    dest=D/'sources.json'
    s=json.dumps(a,indent=2)+'\n'
    if dest.exists():assert dest.read_text()==s
    else:dest.write_text(s)
if __name__=='__main__':acquire()
