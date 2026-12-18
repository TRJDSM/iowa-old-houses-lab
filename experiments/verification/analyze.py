"""Analyze the fixed browser captures. No transformation estimation on real geography."""
import csv, hashlib, json, os, sys
from pathlib import Path
from PIL import Image,ImageChops
import numpy as np
from shapely.geometry import Polygon, Point
root=Path(__file__).resolve().parents[2]
cache=Path(os.environ.get('OIH_CACHE_DIR','~/oih-cache')).expanduser()
folder=cache/'verify-45457'/sys.argv[1]
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
entries=read(root/'data/controls/north-screen-01.json')['entries']
entries={e['key'][-3:-1]:e for e in entries if e['key'][-5:] in ('0063:','0073:')}
sheets={s['id'][-2:]:s for s in read(root/'data/baseline-1901.json')['sheets'] if s['id'][-4:] in ('0063','0073')}
points={n:{} for n in entries}
for n,e in entries.items():
    for o in e['observations']+e.get('seams',[]):
        points[n][tuple(o['uv'])]=o['feature']
        if o.get('neighbor')==entries['63']['key']:
            points['63'][tuple(o['neighborUV'])]='tie '+o['feature']
assert sum(map(len,points.values()))==32
sources={}
for n,e in entries.items():
    for w in [150,200,900,1800 if n=='63' else 1900,2400]:
        url=e['source'].replace('/2400,/',f'/{w},/')
        identity=dict(type='https',url=url,kind='jpg')
        key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
        f=cache/(key+'.jpg')
        digest=sha(f)
        assert digest==read(f.with_suffix('.json.meta'))['sha256']
        if w==2400: assert digest==e['sha256']
        sources[n+'-'+str(w)]=dict(url=url,sha256=digest,bytes=f.stat().st_size,file=f.name)
def canvas(key,n):
    return Image.open(folder/f'{key}-{n}.png').convert('RGBA')
def anchors(t,field):
    return np.array([[p['x'],p['y']] for p in t[field]])
def predict(a,uv): return a[0]+np.array(uv)@(a[1:]-a[0])
def patch(raster,source,xy,a):
    # A local registration diagnostic of delivered JPEG vs isolated RGBA only.
    # Inverse sample the expected patch at canvas pixel centers and compare luma.
    x,y=np.floor(xy).astype(int)
    if min(x,y,raster.width-x,raster.height-y)<14: return []
    ij=np.mgrid[-9:10,-9:10].reshape(2,-1).T[:,::-1]
    pos=(ij+[x+.5,y+.5]-a[0])@np.linalg.inv(a[1:]-a[0])*source.shape[::-1]-.5
    i,j=np.floor(pos).astype(int).T
    ok=(i>=0)&(j>=0)&(i+1<source.shape[1])&(j+1<source.shape[0])
    i,j=i[ok],j[ok]
    fx,fy=(pos[ok]-np.stack([i,j],1)).T
    target=(1-fy)*((1-fx)*source[j,i]+fx*source[j,i+1])+fy*((1-fx)*source[j+1,i]+fx*source[j+1,i+1])
    tile=np.array(raster.crop((x-13,y-13,x+14,y+14)))
    pix=np.array(Image.fromarray(tile).convert('L'),float)
    u,v=ij[ok].T+13
    good=tile[v,u,3]==255
    if good.sum()<100 or np.std(target[good])<4: return []
    t=target[good]-target[good].mean()
    offsets=np.mgrid[-3:4,-3:4].reshape(2,-1)
    col=u[good]+offsets[0,:,None]; row=v[good]+offsets[1,:,None]
    sample=pix[row,col]
    sample-=sample.mean(1,keepdims=True)
    scores=(sample@t)/(np.linalg.norm(sample,axis=1)*np.linalg.norm(t)+1e-8)
    scores[(tile[row,col,3]<255).any(1)]=-1
    idx=int(np.argmax(scores))
    return [*offsets[:,idx],round(scores[idx],4)]
records={}; rows=[]; comparisons=[]
for path in sorted(folder.glob('?-?.json')):
    key=path.stem
    data=records[key]=read(path)
    ratio=data['ratio']
    data['hashes']={n:sha(folder/f'{key}-{n}.png') for n in ('63','73','both')}
    both=canvas(key,'both')
    for n,t in data['sheets'].items():
        assert t['loaded'] and not t['failures']
        src=sources[n+'-'+str(t['width'])]
        source=np.array(Image.open(cache/src['file']).convert('L'),float)
        assert source.shape==(t['height'],t['width'])
        single=canvas(key,n)
        a=anchors(t,'rounded')
        p=t['retained']; u,v=p['x'],p['y']
        mask=Polygon(sheets[n].get('k',[[0,0],[1,0],[1,1],[0,1]]))
        for uv,name in points[n].items():
            x,y=uv
            margin=min((x-u)*240,(p['w']+u-x)*240,(y-v)*round(240*t['height']/t['width']),(p['h']+v-y)*round(240*t['height']/t['width']))
            css=predict(a,uv); screen=css+data['canvas'][:2]
            err=css-predict(anchors(t,'continuous'),uv)
            visible=bool(np.all(screen>=0) and np.all(screen<[data['width'],data['height']]))
            pix=tuple(np.floor(css*ratio).astype(int))
            inside=all(0<=i<limit for i,limit in zip(pix,single.size))
            alpha=single.getpixel(pix)[3] if inside else None
            joint=both.getpixel(pix)[3] if inside else None
            delta=patch(single,source,css*ratio,a*ratio) if visible else []
            rows.append([key,n,name,x,y,int(mask.covers(Point(uv))),round(margin,4),int(visible),alpha,joint,
                         *np.round(screen,3),*np.round(err,3),*(delta or ['','',''])])
    if key[0] in '135' and key[-1]!='2':
        other=str(int(key[0])-1)+'-'+str(1-int(key[-1]))
        for n in ['63','73','both']:
            img1=canvas(key,n);img2=canvas(other,n)
            L,T,W,H=data['canvas'][:4]
            box=(-L*ratio,-T*ratio,(data['width']-L)*ratio,(data['height']-T)*ratio)
            a,b=[np.array(im.crop(box)) for im in [img1,img2]]
            comparisons.append([key,other,n,int(np.count_nonzero((a[:,:,3]>0)^(b[:,:,3]>0))),int(np.any(a!=b,axis=2).sum())])
assert len(rows)==576
with (out/'points.csv').open('w') as f:
    writer=csv.writer(f)
    writer.writerow('state sheet feature u v mask PBX_margin_current_thumb viewport alpha composite_alpha predicted_x_css predicted_y_css rounding_dx_css rounding_dy_css patch_dx_device patch_dy_device correlation'.split())
    writer.writerows(rows)
evidence=dict(sources=sources,assets={ext:sha(folder.parent/('leaflet.'+ext)) for ext in ('js','css')},states=records,
              viewport_diffs_high_first_vs_low_first_sheet_alphaXor_anyChange=comparisons)
(out/'safari.json').write_text(json.dumps(evidence,separators=(',',':'))+'\n')
for z in [15,18]:
    sample=[r for r in rows if records[r[0]]['z']==z]
    seen=[r for r in sample if r[7]]
    strong=[r for r in seen if r[-1]!='' and r[-1]>=.8]
    print(z,len(sample),'visible',len(seen),'min alpha',min(r[8] for r in seen),'alpha<255',sum(r[8]<255 for r in seen),'mask',sum(r[5] for r in sample),'min margin',min(r[6] for r in sample),'round max',max(np.linalg.norm(r[12:14]) for r in sample),'strong',len(strong),'zero',sum(r[-3:-1]==[0,0] for r in strong))
print(comparisons)
print([r for r in rows if r[0]=='1-0' and 'Clark' in r[2]])
