"""Two neighbouring sheets often draw the same houses and lines. How far apart do the copies land? Returns E,N metres to move A onto B."""
import sys
from crop import *
K=1/math.cos(math.radians(41.6))
from PIL import ImageFilter
def ras(l,o,mpp,W,H,Gm):
    im=img(l); a,b,d=[(merc(p)-o)/mpp for p in l['a']]; w,h=im.size; M=np.array([[(b-a)[0]/w,(d-a)[0]/h,a[0]],[(b-a)[1]/w,(d-a)[1]/h,a[1]],[0,0,1]]); I=np.linalg.inv(M)
    t=im.transform((W,H),Image.AFFINE,I[:2].ravel().tolist(),Image.BICUBIC,fillcolor=(200,190,160)); c=np.asarray(t).astype(int); col=(c.max(2)-c.min(2))>75
    gr=t.convert('L'); ink=np.asarray(gr).astype(int)<np.asarray(gr.filter(ImageFilter.BoxBlur(12))).astype(int)-35
    return col,ink
def overlap(A,B,rng=9.,s=.3,inset=3.):
    G=g(dict(A,pb=False),False).intersection(g(dict(B,pb=False),False)).buffer(-inset*K)
    if G.is_empty: return None
    G=max(getattr(G,'geoms',[G]),key=lambda z:z.area)
    if G.area/K/K<400: return None
    x0,y0,x1,y1=G.bounds; mpp=s*K; W,H=int((x1-x0)/mpp)+1,int((y1-y0)/mpp)+1; o=np.array([x0,y0]); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([tuple((np.array(p)-o)/mpp) for p in G.exterior.coords],fill=1); m=np.asarray(m)>0
    fetch([A,B]); (ca,ia),(cb,ib)=ras(A,o,mpp,W,H,G),ras(B,o,mpp,W,H,G); out={'area':round(G.area/K/K),'col':[int((ca&m).sum()*s*s),int((cb&m).sum()*s*s)]}
    def best(P,Q):
        P=P&m;Q=Q&m; n=1<<max(W,H).bit_length(); n=max(n,64)*1; F=np.fft.irfft2(np.fft.rfft2(Q.astype(float),(H+80,W+80))*np.conj(np.fft.rfft2(P.astype(float),(H+80,W+80))),(H+80,W+80)); r=int(rng/s); R=np.roll(F,(r,r),(0,1))[:2*r+1,:2*r+1]; j=np.unravel_index(R.argmax(),R.shape); q=R.copy(); yy,xx=np.ogrid[:2*r+1,:2*r+1]; q[(yy-j[0])**2+(xx-j[1])**2<(2/s)**2]=0
        den=math.sqrt(P.sum()*Q.sum())+1; return dict(E=round((j[1]-r)*s,1),N=round(-(j[0]-r)*s,1),c=round(R.max()/den,2),now=round(R[r,r]/den,2),rival=round(q.max()/den,2))
    if min(out['col'])>40: out['houses']=best(ca,cb)
    if ia[m].sum()>200: out['lines']=best(ia,ib)
    return out
if __name__=='__main__':
    f=lambda r:'-' if not r else ' '.join(f"{k}: E{r[k]['E']:+.1f} N{r[k]['N']:+.1f} (c{r[k]['c']:.2f} rival {r[k]['rival']:.2f})" for k in('houses','lines') if k in r)
    for p in sys.argv[1:]:
        a,b=p.split('-'); full=lambda l:dict(l,k=None) if l['r']=='full' else l
        print(p,'| before',f(overlap(full(L0(a)),full(L0(b)))),'| trial',f(overlap(full(L1(a)),full(L1(b)))),flush=True)
