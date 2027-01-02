"""hand-picked shared corners -> one true-scale slide and turn. Each neighbour is reported on its own."""
from reg1 import *
PL={}   # positions used: full-plane corners
def pos(n):
    if n in PL: return dict(base(n),pb=False,k=None,a=PL[n])
    if n in FX: return dict(base(n),pb=False,k=None,a=FX[n]['new'])
    return dict(base(n),pb=False,k=None)
def gp(n,q): return merc(uv2ll(pos(n),(q[0]/100,q[1]/100)))
def fit_(n,PAIRS,lim=None,use=None,save=True):
    """PAIRS {neighbour:[(page pt,neighbour pt)...]} in percent"""
    s=std(dict(base(n),pb=False,k=None)); A=[];B=[];W=[];src=[]
    for m,ps in PAIRS.items():
        for a,b in ps: A.append(merc(uv2ll(s,(a[0]/100,a[1]/100)))); B.append(gp(m,b) if isinstance(m,str) and m[0]!='@' else b); W.append(1/math.sqrt(len(ps)) if use is None or m in use else 0); src.append(m)
    A=np.array(A);B=np.array(B);w0=np.array(W);w=w0.copy()
    for _ in range(40):
        ca=(A*w[:,None]).sum(0)/w.sum(); cb=(B*w[:,None]).sum(0)/w.sum(); X=A-ca;Y=B-cb; th=math.atan2((w*(X[:,0]*Y[:,1]-X[:,1]*Y[:,0])).sum(),(w*(X*Y).sum(1)).sum())
        R=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]]); T=(R@X.T).T+cb; e=np.hypot(*(T-B).T)/K; w=w0/np.maximum(e,1.)
    ml=lambda m:[math.degrees(2*math.atan(math.exp(-m[1]/6378137))-math.pi/2),math.degrees(m[0]/6378137)]
    new=[ml(R@(merc(p)-ca)+cb) for p in s['a']]; b0=dict(base(n),pb=False,k=None); l=dict(b0,a=new)
    print(f'== {n} turn {math.degrees(th):+.2f}; from original, corners E,N ft',[tuple(round(float(v)) for v in (merc(uv2ll(l,q))-merc(uv2ll(b0,q)))*[1,-1]*3.28/K) for q in((0,0),(1,0),(0,1),(1,1))])
    for m in PAIRS:
        i=[j for j in range(len(src)) if src[j]==m]; d=((B-T)[i]*[1,-1])*3.28/K; print(f'   {m:6s} {len(i)} corners, miss mean {np.mean(np.hypot(*d.T)):.1f} ft; E,N',[(round(float(a)),round(float(b))) for a,b in d])
    PL[n]=new
    if save: json.dump(dict(a=new),open(f'r1_{n}.json','w'))
    return new
def px(L,sx,sy,ox=0,oy=0): return [(ox+x/sx,oy+y/sy) for x,y in L]
