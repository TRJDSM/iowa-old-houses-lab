from acquire import D,ROOT,old,cache,WEB,json,Image,hashlib
import numpy as np
from lab_coordinates import grid_xy,viewer_web
from PIL import ImageDraw,ImageFont,ImageOps
from pyproj import Proj
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
def read(p):return json.loads((D/p).read_text())
def digest(p):return hashlib.sha256((D/p).read_bytes()).hexdigest()
def save(p,data):
    out=json.dumps(data,indent=2,allow_nan=False,default=lambda v:v.tolist())+'\n'
    if (D/p).exists():assert (D/p).read_text()==out,p
    else:(D/p).write_text(out)
src=read('sources.json')
def path(k):
    s=src[k]
    if 'scan' in s:r=cache['scan'](s['scan'])
    elif 'jpeg' in s:r=cache['hit'](dict(type='https',url=s['jpeg'],kind='jpg'),'jpg')
    else:r=cache['hit'](dict(type='https',url=s['url'],kind='json'),'json')
    assert r['sha256']==s.get('imageSHA',s['sha256'])
    return r['path']
def scan(n,size=None):
    with Image.open(path(str(n))) as im:
        return im.resize(size,Image.Resampling.LANCZOS) if size else im.copy()
rec={int(e['key'][-5:-1]):e for e in old['entries'] if e['key'].endswith(':')}
sheets={int(e['id'][-4:]):e for e in read('../../data/baseline-1901.json')['sheets'] if not e.get('part') and 'g02629190101:' in e['id']}
a={n:v['a'] for n,v in sheets.items()}
ext=src['1930']['extent']
for k in ('1950','2023_2025_nc'):assert src[k]['extent']==ext and src[k]['size']==src['1930']['size']
origin=np.array([ext['xmin'],ext['ymax']])
step=(np.array([ext['xmax'],ext['ymin']])-origin)/src['1930']['size']
def pix(web):return (web-origin)/step
def web(p):return origin+step*p
def ll(xy):return np.stack(WEB.transform(*np.array(xy).T),axis=-1)
par={f['attributes']['OBJECTID']:pix(ll(f['geometry']['rings'][0])) for f in json.load(open(path('parcels')))['features']}
def font(s,b=False):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if b else '')+'.ttf',s)
def drawpar(im,start=(0,0),zoom=1,col='#009992',labels=False):
    d=ImageDraw.Draw(im)
    for oid,ring in par.items():
        p=(ring-start)*zoom
        d.line([tuple(q) for q in p],fill=col,width=1)
        if labels:
            c=Polygon(p).centroid
            d.text((c.x,c.y),str(oid)[-4:],font=font(10),fill='black',anchor='mm')
if __name__=='__main__':
    m=Image.new('RGB',(1280,1570),'white')
    drawpar(m,(450,200),1,labels=True)
    m.save('/tmp/s73ref.png')
    for k in ['1930','1950','2023_2025_nc']:
        im=Image.open(path(k));im.load()
        im.crop((540,260,1670,1260)).save('/tmp/s73'+k+'.jpg',quality=94)
    for n in [63,69,73,74,79,80]:
        assert a[n]==rec[n]['anchorBefore']
        print(n,pix(viewer_web(a[n],[[0,0],[1,1]])).round())
        h=cache['hit'](dict(type='https',url=rec[n]['source'],kind='jpg'),'jpg')
        print(bool(h and h['sha256']==rec[n]['sha256']))
