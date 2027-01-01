"""Render Revised 1901 the way the viewer does (affine + mask + paper trim, darken), from live LOC JPEGs."""
import json,re,math,hashlib,subprocess,os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageChops
from shapely.geometry import Polygon,box
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../..'))+'/'; HERE=os.environ.get('OIH_WORK') or os.getcwd()
SB='https://tile.loc.gov/image-services/iiif/service:gmd:gmd415m:g4154m:g4154dm:'
html=open(os.environ.get('OIH_VIEWER') or ROOT+'review.html').read()
SH={s['id']+':'+(s.get('part') or ''):s for s in json.loads(re.search(r'const SHEETS=(.*?);',html)[1])}
TR=json.loads(re.search(r'const reviewTrims=(.*?);\n',html)[1]); SO=json.loads(re.search(r'const revisedSouthMasks=(.*?);\n',html)[1])
ER=json.loads(re.search(r'const edgeRepairs=(.*?);\n',html)[1])
REV=[k for k in SH if k in set(re.findall(r'"(g0262919010\d:[^"]*?:\w*)"',re.search(r'const REVIEWED1901=(.*?);',html)[1]))]
def key(n):
    m=re.match(r'(\d+)(\w*)$',n); v='g02629190101:02629_01' if int(m[1])<95 else 'g02629190102:02629_02'
    return f'{v}_1901-{int(m[1]):04d}:{m[2]}'
def name(k): return str(int(k.split('-')[1].split(':')[0]))+k.split(':')[-1]
def layer(sid,**o):
    s={**SH[sid],**ER.get(sid,{})}
    if sid in ER and not o: return dict(key=sid,a=s['a'],r=s.get('r') or 'full',k=s['k'],pb=False)
    return dict(key=sid,a=o.get('a',s['a']),r=o.get('r',s.get('r') or 'full'),k=o['k'] if 'k' in o else (TR.get(sid) or SO.get(sid) or s.get('k')),pb=o.get('pb',sid not in TR))
def merc(p): return np.array([p[1]*math.pi/180*6378137, -math.log(math.tan(math.pi/4+p[0]*math.pi/360))*6378137])
def width(l):
    m=re.match(r'pct:[\d.]+,[\d.]+,([\d.]+),',l['r']); return max(150,round(2400*(float(m[1])/100 if m else 1)))
def path(l):
    return f"{HERE}/img/{name(l['key'])}_{l['r'].replace(':','').replace(',','_')}.jpg"
def url(l): return SB+l['key'].rsplit(':',1)[0]+f"/{l['r']}/{width(l)},/0/default.jpg"
def fetch(ls):
    todo=[l for l in ls if not os.path.exists(path(l))]
    for i in range(0,len(todo),3):
        ps=[(l,subprocess.Popen(['curl','-sS','-f','-m','50','-o',path(l)+'.part',url(l)])) for l in todo[i:i+3]]
        for l,p in ps:
            if p.wait()==0: Image.open(path(l)+'.part').load(); os.rename(path(l)+'.part',path(l))
            else: print('FETCH FAILED',name(l['key']))
C={}
def img(l):
    p=path(l)
    if p not in C: C[p]=Image.open(p).convert('RGB')
    return C[p]
def pbx(im):
    W=240;H=max(40,round(W*im.height/im.width)); d=np.asarray(im.resize((W,H),Image.BILINEAR)).astype(int).sum(2)/3>110
    rf=d.mean(1);cf=d.mean(0);T=.9
    f=lambda v:(next((i for i,x in enumerate(v) if x>=T),0),next((i for i in range(len(v)-1,-1,-1) if v[i]>=T),len(v)-1))
    (y0,y1),(x0,x1)=f(rf),f(cf); a,b,e,g=x0/W,y0/H,(x1+1)/W,(y1+1)/H
    if a>.06:a=0
    if b>.06:b=0
    if 1-e>.06:e=1
    if 1-g>.06:g=1
    return None if max(a,b,1-e,1-g)<.004 else (a,b,e,g)
def uvpoly(l,im=True):
    P=Polygon(l['k']) if l['k'] else box(0,0,1,1)
    if not P.is_valid: P=P.buffer(0)
    P=P.intersection(box(0,0,1,1))
    if l['pb'] and im and os.path.exists(path(l)):
        t=pbx(img(l)); P=P.intersection(box(*t)) if t else P
    return P
def to_ground(l,P):
    a,b,d=map(merc,l['a']); from shapely.affinity import affine_transform as T
    u,v=b-a,d-a; return T(P,[u[0],v[0],u[1],v[1],a[0],a[1]])
def g(l,im=True): return to_ground(l,uvpoly(l,im))
def uv2ll(l,uv):
    a,b,d=map(merc,l['a']); x,y=a+uv[0]*(b-a)+uv[1]*(d-a); return math.degrees(2*math.atan(math.exp(-y/6378137))-math.pi/2),math.degrees(x/6378137)
def render(ls,center,span,px=1000,labels=True,outline=()):
    """span = ground metres across."""
    c=merc(center); k=1/math.cos(math.radians(center[0])); mpp=span*k/px; o=c-px*mpp/2
    out=Image.new('RGB',(px,px),(255,255,255)); dr=[]
    for l in ls:
        G=g(l)
        if not G.intersects(box(o[0],o[1],o[0]+px*mpp,o[1]+px*mpp)): continue
        im=img(l); a,b,d=[(merc(p)-o)/mpp for p in l['a']]; w,h=im.size
        M=np.array([[(b-a)[0]/w,(d-a)[0]/h,a[0]],[(b-a)[1]/w,(d-a)[1]/h,a[1]],[0,0,1]]); I=np.linalg.inv(M)
        t=im.transform((px,px),Image.AFFINE,I[:2].ravel().tolist(),Image.BICUBIC,fillcolor=(255,255,255))
        m=Image.new('L',(px,px),0); q=ImageDraw.Draw(m)
        for p in getattr(G,'geoms',[G]):
            e=[tuple((np.array(x)-o)/mpp) for x in p.exterior.coords]; q.polygon(e,fill=255); dr.append((name(l['key']),e))
        out=ImageChops.darker(out,Image.composite(t,Image.new('RGB',(px,px),(255,255,255)),m))
    q=ImageDraw.Draw(out)
    for n,e in dr:
        if n in outline: q.line(e+[e[0]],fill=(255,0,200),width=2)
    return out
def pair(name_,before,after,center,span,px=800,outline=()):
    A=render(before,center,span,px,outline=outline);B=render(after,center,span,px,outline=outline); o=Image.new('RGB',(2*px+20,px+34),(20,20,20)); o.paste(A,(0,34)); o.paste(B,(px+20,34)); q=ImageDraw.Draw(o); q.text((10,10),'BEFORE  '+name_,fill='white',font_size=18); q.text((px+30,10),'AFTER  '+name_,fill='white',font_size=18); return o
