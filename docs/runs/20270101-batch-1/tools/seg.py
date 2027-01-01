"""Each modern block edge (>=14 m) is an independent control: signed perpendicular offset to the printed line."""
import sys
from fit import *
K=1/math.cos(math.radians(41.6))
DD={}
def D_(l):
    """Chessboard distance in pixels to the nearest dark line, capped at 16. Cached: it depends only on the scan."""
    p=path(l); f=f"{HERE}/dc/{os.path.basename(p)[:-4]}.npy"
    if p in DD: return DD[p]
    if os.path.exists(f): DD[p]=np.load(f); return DD[p]
    im=img(l).convert('L'); bg=im.filter(ImageFilter.BoxBlur(20)); dk=np.asarray(im).astype(np.int16)<np.asarray(bg).astype(np.int16)-40
    D=np.full(dk.shape,16,np.uint8); D[dk]=0; c=dk
    for i in range(1,14):
        n=c.copy(); n[1:]|=c[:-1]; n[:-1]|=c[1:]; m=n.copy(); m[:,1:]|=n[:,:-1]; m[:,:-1]|=n[:,1:]
        D[m&~c]=i; c=m
    np.save(f,D); DD[p]=D; return D
def controls(l,rng=7,step=.25,tag=None,mask=True):
    E=edges(parcels([l],'t_'+(tag or name(l['key'])))); D=D_(l); H,W=D.shape; a,b,d=map(merc,l['a']); A=np.array([b-a,d-a]).T; M=np.linalg.inv(A); mp=np.hypot(*(b-a))/W/K
    B=to_ground(l,uvpoly(dict(l,pb=False),False) if mask else box(0,0,1,1)).buffer(-2); out=[]
    for ln in getattr(E,'geoms',[E]):
        c=np.array(ln.simplify(.8).coords)
        for p,q in zip(c[:-1],c[1:]):
            from shapely.geometry import LineString
            s=LineString([p,q]).intersection(B)
            for s in getattr(s,'geoms',[s]):
                L=s.length/K
                if L<14: continue
                P=np.array(s.coords[0]);Q=np.array(s.coords[-1]); t=(Q-P)/np.hypot(*(Q-P)); n=np.array([-t[1],t[0]])
                if (abs(n[0])>abs(n[1]) and n[0]<0) or (abs(n[1])>=abs(n[0]) and n[1]<0): n=-n
                pts=P+np.linspace(.04,.96,max(20,int(L/.7)))[:,None]*(Q-P)
                R=np.arange(-rng,rng+.01,step); sc=[]
                for r in R:
                    u=(pts+n*r*K-a)@M.T*[W,H]; i=np.clip(u.round().astype(int),0,[W-1,H-1]); sc.append(np.minimum(D[i[:,1],i[:,0]]*mp,2).mean())
                sc=np.array(sc); j=sc.argmin(); rv=sc[abs(R-R[j])>1.75].min()
                m=(P+Q)/2; uv=(M@(m-a))
                out.append(dict(off=float(R[j]),s=float(sc[j]),riv=float(rv),L=L,ax='x' if abs(n[0])>abs(n[1]) else 'y',n=n.tolist(),m=m.tolist(),uv=uv.round(3).tolist()))
    return out
def good(C): return [c for c in C if c['s']<.3 and c['riv']-c['s']>.25 and abs(c['off'])<6.9]
def solve(G,model,w=None):
    o=np.array([c['off'] for c in G]); N=np.array([c['n'] for c in G]); U=np.array([c['uv'] for c in G])-.5
    A={'orig':np.zeros((len(G),0)),'shift':N,'rigid':np.c_[N,N[:,0]*U[:,1]*1.18-N[:,1]*U[:,0]],'affine':np.c_[N,N[:,:1]*U,N[:,1:]*U]}[model]
    if A.shape[1]==0: return lambda g:0.
    p=np.linalg.lstsq(A,o,rcond=None)[0]
    def f(g):
        n,u=np.array(g['n']),np.array(g['uv'])-.5; r={'shift':n,'rigid':np.r_[n,n[0]*u[1]*1.18-n[1]*u[0]],'affine':np.r_[n,n[0]*u,n[1]*u]}[model]; return float(r@p)
    f.p=p; return f
def loo(G,model):
    # hold out every control in the same quarter-size zone together
    z=[(int(c['uv'][0]*3),int(c['uv'][1]*3)) for c in G]; e=[]
    for v in set(z):
        tr=[c for c,q in zip(G,z) if q!=v]
        if len(tr)<8: return float('nan')
        f=solve(tr,model); e+=[c['off']-f(c) for c,q in zip(G,z) if q==v]
    return float(np.sqrt(np.mean(np.square(e))))
def summary(n,l=None,verbose=False,tag=None):
    l=l or layer(key(n)); fetch([l]); C=controls(l,tag=tag); G=good(C)
    print(f"== {n}: {len(C)} edges, {len(G)} clear; median |off| {np.median([abs(c['off']) for c in G]) if G else 0:.2f}; within 2 m {sum(abs(c['off'])<=2 for c in G)}; zone-held-out rmse",{m:round(loo(G,m),2) for m in('orig','shift','rigid','affine')} if len(G)>8 else '')
    for ax in 'xy':
        print('  ',ax,' '.join('%+.1f@%.2f,%.2f'%(c['off'],*c['uv']) for c in sorted([c for c in G if c['ax']==ax],key=lambda c:c['uv'])))
    return G
if __name__=='__main__':
    for n in sys.argv[1:]: summary(n)
