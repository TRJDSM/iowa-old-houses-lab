"""Bounded study rectangle, public attributes only. No originals in Git."""
from pathlib import Path
import sys,json,hashlib,re
from urllib.parse import urlencode
from urllib.request import urlopen
D=Path(__file__).resolve().parent
root=D.parents[2]
sys.path.insert(0,str(root/'experiments/s73-20261218'))
from acquire import cache,WEB,ne,Image,get
def read(name):return json.loads((D/name).read_text())
def save(name,x):
    s=json.dumps(x,indent=1,default=lambda z:z.tolist(),allow_nan=False)+'\n'
    f=D/name
    if f.exists():assert f.read_text()==s,name
    else:f.write_text(s)
def acquire():
    a={}
    for n in [64,65,66,67,47,49]:
        r=cache['scan']('02629_01_1901-%04d'%n)
        with Image.open(r['path']) as im:
            a[str(n)]=dict(source=r['scan'],size=im.size,sha256=r['sha256'])
            im.thumbnail((2400,3000),Image.Resampling.LANCZOS)
            if n==64:im=im.transpose(Image.Transpose.ROTATE_270)
            a[str(n)]['work']=im.size
            im.save('/tmp/u%d.png'%n)
            im.thumbnail((740,800));im.save('/tmp/u%d.jpg'%n,quality=94)
        print(n)
    bbox=[-93.6396,41.5988,-93.6241,41.6037]
    u=ne['parcelQuery'].split('?')[0]+'?'+urlencode(dict(geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,where='1=1',spatialRel='esriSpatialRelIntersects',f='json'))
    ids,a['ids']=get(u+'&returnIdsOnly=true')
    g,a['parcels']=get(u+'&outFields=OBJECTID&returnGeometry=true')
    assert sorted(ids['objectIds'])==sorted(f['attributes']['OBJECTID'] for f in g['features']) and g['spatialReference']['wkid']==4326 and not g.get('exceededTransferLimit')
    print(len(g['features']))
    a['count']=len(g['features'])
    x,y=WEB.transform(*bbox[:2]);X,Y=WEB.transform(*bbox[2:])
    for name in ['2023_2025_nc','1950']:
        url=ne['aerials'][name]['url'].split('?')[0]+'?'+urlencode(dict(bbox=','.join(map(str,[x,y,X,Y])),bboxSR=3857,imageSR=3857,size='3000,%d'%round(3000*(Y-y)/(X-x)),format='jpg',f='json'))
        m,a[name]=get(url)
        jpg=url.replace('f=json','f=image');r=cache['fetch'](jpg,'jpg',8)
        with Image.open(r['path']) as im:
            im.load();assert im.size==(m['width'],m['height']) and m['extent']['spatialReference']['latestWkid']==3857
        a[name].update(jpg=jpg,digest=r['sha256'],size=im.size,extent=m['extent'])
        print(name,im.size)
    u='https://trjdsm.github.io/iowa-old-houses/'
    b=urlopen(u,timeout=15).read(3000000)
    assert hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()=='e879d2575dd64c9d68e050f62e9c6624d2e5e477'
    a['pinSource']=u
    a['pins']=[[float(y),float(x),int(yr),addr] for y,x,yr,addr in re.findall(r'\[(41\.\d+),(-93\.\d+),(18\d\d),"([^"]+)","Des Moines","Polk"',b.decode()) if bbox[0]<float(x)<bbox[2] and bbox[1]<float(y)<bbox[3]]
    save('sources.json',a)
if __name__=='__main__':acquire()
