"""Fixed Sanborn scale, wide search. Coarse slide search first, so the result does not depend on the old position being close."""
import sys
from std import *
def coarse(l,tag,rng=24,step=1.5,top=4):
    E=edges(parcels([l],'t_'+tag)); D=D_(l); H,W=D.shape; a,b,d=map(merc,l['a']); M=np.linalg.inv(np.array([b-a,d-a]).T); mp=np.hypot(*(b-a))/W/K
    e=E.intersection(to_ground(l,uvpoly(dict(l,pb=False),False)).buffer(-3)); pts=[]
    for s in getattr(e,'geoms',[e]):
        if s.length>10*K: pts+=[s.interpolate(t).coords[0] for t in np.arange(0,s.length,2.5*K)]
    pts=np.array(pts)
    if len(pts)<40: return [],None
    if len(pts)>2500: pts=pts[::len(pts)//2500+1]
    R=np.arange(-rng,rng+.1,step); S=np.empty((len(R),len(R)))
    for y,dy in enumerate(R):
        for x,dx in enumerate(R):
            q=(pts-np.array([dx,-dy])*K-a)@M.T*[W,H]; i=np.clip(q.round().astype(int),0,[W-1,H-1]); S[y,x]=np.minimum(D[i[:,1],i[:,0]]*mp,2).mean()
    out=[]; Q=S.copy(); yy,xx=np.ogrid[:len(R),:len(R)]
    for _ in range(top):
        j=np.unravel_index(Q.argmin(),Q.shape); out.append((float(R[j[1]]),float(R[j[0]]),round(float(S[j]),3))); Q[(yy-j[0])**2+(xx-j[1])**2<(4/step)**2]=9
    return out,float(S[len(R)//2,len(R)//2])
def sh(l,E,N):
    f=lambda p:(lambda x:[math.degrees(2*math.atan(math.exp(-x[1]/6378137))-math.pi/2),math.degrees(x[0]/6378137)])(merc(p)+np.array([E,-N])*K)
    return dict(l,a=[f(p) for p in l['a']])
def mass(G): return sum(c['L'] for c in G if abs(c['off'])<=2)
def val(l,tag):
    C=controls(l,tag=tag); G=good(C); q=st(G); q['L']=round(mass(G)); q['all']=len(C); q['a']=l['a']; return q,G
def wide(n,l=None):
    l=l or layer(key(n)); fetch([l]); s0=std(l); C,now=coarse(s0,n); R=[]
    for e,m,sc in [(0,0,now)]+C:
        s=sh(s0,e,m); best=None
        for _ in range(4):
            q,G=val(s,n); k=(q['L'],-q.get('mean',9))
            if best is None or k>best[0]: best=(k,q)
            if len(G)<5: break
            f,H=robust(G,'rigid'); s=std(move(s,f))
        R.append(best[1])
    R.sort(key=lambda q:-q['L']); b=R[0]; o,_=val(l,n)
    d=lambda a,c:max(float(np.hypot(*(merc(x)-merc(y))))/K for x,y in zip(a,c)); riv=next((q for q in R[1:] if d(q['a'],b['a'])>4),None)
    if b['n']>=9: b['loo']=round(loo(good(controls(dict(l,a=b['a']),tag=n)),'rigid'),2)
    opts=[]
    for q in R:
        if all(d(q['a'],p['a'])>2.5 for p in opts): opts.append(dict(q,mv=round(d(q['a'],l['a']),1)))
    b.update(rivL=riv and riv['L'],moved=round(d(b['a'],l['a']),1)); return dict(orig=o,fit=b,coarse=C,opts=opts[:4])
if __name__=='__main__':
    i,k,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; L=sys.argv[4:] or [name(q) for q in SH]; out={}
    for n in L[i::k]:
        try: out[n]=wide(n)
        except Exception as ex: out[n]=dict(err=repr(ex)[:120])
        json.dump(out,open(f'{f}{i}.json','w'))
