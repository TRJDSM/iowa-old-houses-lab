"""Nothing unique may vanish: every strip removed from a sheet must have its coloured buildings and black ink visible in the result."""
import sys
from cut import *
K=1/math.cos(math.radians(41.6)); from PIL import ImageFilter
N=json.load(open('N.json')); ALL=[x for x in after(N)]; NEWN=[n for n in PL.own(inplane)]
def col(im): a=np.asarray(im).astype(int); return a.max(2)-a.min(2)>70
def blk(im):
    a=np.asarray(im).astype(int).sum(2)/3; h=np.asarray(im.filter(ImageFilter.BoxBlur(9))).astype(int).sum(2)/3; return (a<85)&(h>105)&(a<h-45)
def dil(m,r):
    c=np.pad(m.astype(np.int32),((r+1,r),(r+1,r))).cumsum(0).cumsum(1); k=2*r+1; return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])>0
GB=[(x,g(x,False)) for x in ALL]; i,k=int(sys.argv[1]),int(sys.argv[2]); fl=0
for n in [q for q in N if q[:2]!='38'][i::k]:
    l=dict(base(n),k=None) if n in NEWN else cur(n); own=g(N[n],False).buffer(.2); P=(to_ground(l,box(.012,.014,.985,.98)) if n in NEWN else g(l)).difference(own)
    for q in getattr(P,'geoms',[P]):
        inn=q.buffer(-1.2)
        if q.area*.56<20 or inn.is_empty: continue
        for inn in getattr(inn,'geoms',[inn]):
            if inn.area*.56<8: continue
            x0,y0,x1,y1=inn.bounds; c=((x0+x1)/2,(y0+y1)/2); ll=(math.degrees(2*math.atan(math.exp(-c[1]/6378137))-math.pi/2),math.degrees(c[0]/6378137)); span=max(x1-x0,y1-y0)*.7477+6; p=min(1300,int(span/.22)); s=span/p
            only=dict(l,pb=False,k=[list(t) for t in toUV(l,inn).exterior.coords][:-1]); nb=[x for x,z in GB if z.intersects(inn.buffer(6))]; fetch(nb); a=render([only],ll,span,p); b=render(nb,ll,span,p)
            for kind,f,tol,lim in(('building',col,4,4),('ink',blk,4,1.2)):
                M=f(a.filter(ImageFilter.BoxBlur(1)) if kind=='building' else a); B=dil(f(b),int(tol/s)); L=M&~B
                if L.sum()*s*s>lim:
                    fl+=kind=='building'; ys,xs=np.nonzero(L); m=xs.mean(),ys.mean(); pt=(np.array(merc(ll))+(np.array(m)-p/2)*s*K); uv=np.array(toUV(l,Polygon([pt,pt+[1,0],pt+[0,1]])).exterior.coords[0])*100
                    print('LOST',kind,n,'NEW' if n in NEWN else 'APPROVED','%.0f m2'%(L.sum()*s*s),'centre uv %.0f,%.0f'%tuple(uv)); aa=np.asarray(a).copy(); aa[dil(L,2)]=(255,0,0); o=Image.new('RGB',(2*p,p)); o.paste(Image.fromarray(aa),(0,0)); o.paste(b,(p,0)); o.save(f'out/L_{kind}_{n}_{int(uv[0])}_{int(uv[1])}.png')
print('done',i,'building flags',fl)
