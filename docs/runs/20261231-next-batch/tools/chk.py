"""Nothing unique may vanish. Every strip removed from a sheet must have its coloured buildings and black ink visible in the result."""
import sys
from cut import *
from PIL import ImageFilter
N=json.load(open('N.json')); by={name(l['key']):l for l in N.values()}; A=[x for x in R_() if name(x['key']) not in by]; ALL=[x for x in A if os.path.exists(path(x))]+list(N.values())
def col(im): a=np.asarray(im).astype(int); return a.max(2)-a.min(2)>70
def blk(im):
    a=np.asarray(im).astype(int).sum(2)/3; h=np.asarray(im.filter(ImageFilter.BoxBlur(9))).astype(int).sum(2)/3; return (a<85)&(h>105)&(a<h-45)
def dil(m,r):
    c=np.pad(m.astype(np.int32),((r+1,r),(r+1,r))).cumsum(0).cumsum(1); k=2*r+1
    return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])>0
def old(n): return layer(key(n)) if key(n) in REV else dict(lay(n),k=layer(key(n))['k'])
bad=0
GB={id(x):g(x,False) for x in ALL}
sh=int(sys.argv[1]) if len(sys.argv)>1 else 0; ns=int(sys.argv[2]) if len(sys.argv)>2 else 1
for n in list(by)[sh::ns]:
    l=old(n); P=g(l,False).difference(g(by[n],False).buffer(.2)) if n not in FULL else to_ground(l,box(0,0,1,1)).difference(g(by[n],False).buffer(.2))
    for q in getattr(P,'geoms',[P]):
        if q.area*.56<20: continue
        x0,y0,x1,y1=q.bounds; c=((x0+x1)/2,(y0+y1)/2); ll=(math.degrees(2*math.atan(math.exp(-c[1]/6378137))-math.pi/2),math.degrees(c[0]/6378137)); span=max(x1-x0,y1-y0)*.7477+4; p=min(1300,int(span/.22)); s=span/p
        inn=q.buffer(-1.2)
        if inn.is_empty: continue
        only=dict(l,pb=False,k=[list(t) for t in toUV(l,max(getattr(inn,'geoms',[inn]),key=lambda z:z.area)).exterior.coords][:-1]); a=render([only],ll,span,p); b=render([x for x in ALL if GB[id(x)].intersects(q.buffer(6))],ll,span,p)
        for kind,f,tol,lim in(('building',col,4,4),('ink',blk,4,1.2)):
            M=f(a.filter(ImageFilter.BoxBlur(1)) if kind=='building' else a); B=dil(f(b),int(tol/s)); L=M&~B
            if L.sum()*s*s>lim:
                from PIL import Image as I
                if kind=='building': bad+=1
                ys,xs=np.nonzero(L); aa=np.asarray(a).copy(); aa[dil(L,2)]=(255,0,0); a2=Image.fromarray(aa); print('LOST',kind,n,'%.1f m2'%(L.sum()*s*s),'px',xs.min(),xs.max(),ys.min(),ys.max(),'of',p); o=Image.new('RGB',(2*p,p)); o.paste(a2,(0,0)); o.paste(b,(p,0)); d=ImageDraw.Draw(o); [d.rectangle((xs.min()+t,ys.min(),xs.max()+t,ys.max()),outline='red',width=3) for t in(0,p)]; o.save(f'out/L_{kind}_{n}_{int(q.area)}.png')
print('building flags',bad)
