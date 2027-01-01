"""Rank sheets: robust fits on block-edge controls, scored on zones left out of the fit, then re-measured after the move."""
import sys
from seg import *
def move(l,f):
    p=-f.p*K; out=[]
    for u,v in((0,0),(1,0),(0,1)):
        a,b,d=map(merc,l['a']); x=a+u*(b-a)+v*(d-a); q=np.array([u-.5,v-.5])
        if len(p)==2: D=p
        elif len(p)==3: D=p[:2]+p[2]*np.array([q[1]*1.18,-q[0]])
        else: D=np.array([p[0]+p[2]*q[0]+p[3]*q[1],p[1]+p[4]*q[0]+p[5]*q[1]])
        x=x+D; out.append([round(math.degrees(2*math.atan(math.exp(-x[1]/6378137))-math.pi/2),7),round(math.degrees(x[0]/6378137),7)])
    return dict(l,a=out)
def robust(G,m,cut=2.):
    f=solve(G,m); H=G
    for c in(4,3,cut,cut):
        H2=[c_ for c_ in G if abs(c_['off']-f(c_))<c]
        if len(H2)<max(6,len(G)*.5): return f,H
        H=H2; f=solve(H,m)
    return f,H
def st(G): o=np.abs([c['off'] for c in G]); return dict(n=len(G),med=round(float(np.median(o)),2),mean=round(float(o.mean()),2),in2=round(float((o<=2).mean()),2)) if len(G) else dict(n=0)
def run(n):
    l=layer(key(n)); fetch([l]); G=good(controls(l)); r=dict(orig=st(G),loo={})
    if len(G)>=9:
        r['loo']={m:round(loo(G,m),2) for m in('orig','shift','rigid','affine')}
        for m in('shift','rigid','affine'):
            f,H=robust(G,m); l2=move(l,f); G2=good(controls(l2,tag=n)); r[m]=dict(**st(G2),kept=len(H),p=f.p.round(2).tolist(),a=l2['a'])
    return r
if __name__=='__main__':
    i,k=int(sys.argv[1]),int(sys.argv[2]); L=sys.argv[3:]
    if not L: L=[name(e['key']) for e in json.load(open(ROOT+'data/placement-tracker.json'))['entries'] if e['status'] in('deferred','rejected') and os.path.exists(f"parc_t_{name(e['key'])}.json")]
    out={}
    for n in L[i::k]:
        try: out[n]=run(n)
        except Exception as ex: out[n]=dict(err=repr(ex)[:120])
        json.dump(out,open(f'scan{i}.json','w'))
