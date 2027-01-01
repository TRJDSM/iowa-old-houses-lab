"""Do a sheet's own copies of its neighbours' lines and houses land on the neighbours? z = how far agreement at this position stands above chance within 30 ft."""
import sys
from ovl import *
def zed(A,B,rng=9.,s=.35):
    G=g(dict(A,pb=False,k=None) if A['r']=='full' else dict(A,pb=False),False).intersection(g(dict(B,pb=False,k=None) if B['r']=='full' else dict(B,pb=False),False)).buffer(-2.5*K)
    if G.is_empty: return None
    G=max(getattr(G,'geoms',[G]),key=lambda z:z.area)
    if G.area/K/K<500: return None
    x0,y0,x1,y1=G.bounds; mpp=s*K; W,H=int((x1-x0)/mpp)+1,int((y1-y0)/mpp)+1; o=np.array([x0,y0]); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([tuple((np.array(p)-o)/mpp) for p in G.exterior.coords],fill=1); m=np.asarray(m)>0
    fetch([A,B]); (ca,ia),(cb,ib)=ras(A,o,mpp,W,H,G),ras(B,o,mpp,W,H,G); r=int(rng/s); out={}
    yy,xx=np.ogrid[-r:r+1,-r:r+1]; near=(yy**2+xx**2)<=(1.6/s)**2
    for t,P,Q in(('h',ca,cb),('l',ia,ib)):
        P=P&m;Q=Q&m
        if min(P.sum(),Q.sum())*s*s<(30 if t=='h' else 15): continue
        S=(H+2*r+2,W+2*r+2); F=np.fft.irfft2(np.fft.rfft2(Q.astype(float),S)*np.conj(np.fft.rfft2(P.astype(float),S)),S); R=np.roll(F,(r,r),(0,1))[:2*r+1,:2*r+1]
        far=R[~near]; j=np.unravel_index(R.argmax(),R.shape); out[t]=(round(float((R[near].max()-far.mean())/(far.std()+1e-9)),1),round((j[1]-r)*s,1),round(-(j[0]-r)*s,1),round(float((R.max()-far.mean())/(far.std()+1e-9)),1))
    return out
def nbrs(l): 
    G=g(dict(l,pb=False,k=None) if l['r']=='full' else dict(l,pb=False),False); return [x for x in R_() if x['key']!=l['key'] and x['key'].split(':')[1]!=l['key'].split(':')[1] and g(dict(x,pb=False,k=None) if x['r']=='full' else dict(x,pb=False),False).intersection(G).area*.56>500]
def table(n,opts):
    L=dict(layer(key(n)),pb=False); NB=nbrs(L); res=[]
    for t,a in opts:
        A=dict(L,a=a); row={}
        for b in NB:
            z=zed(A,b)
            if z: row[name(b['key'])]=z
        res.append((t,row))
    return res
if __name__=='__main__':
    from sfit import *
    i,k=int(sys.argv[1]),int(sys.argv[2]); out={}
    for n in sys.argv[3:][i::k]:
        w=wide(n); l=layer(key(n)); T=table(n,[('now',l['a'])]+[(f"opt{j}",o['a']) for j,o in enumerate(w['opts'])]); s=[f"== {n}"]
        for j,(t,row) in enumerate(T):
            q=w['orig'] if t=='now' else w['opts'][j-1]; tot=sum(v[0] for r in row.values() for v in r.values())
            s.append(f"  {t} spots {q['n']} {'-' if not q['n'] else round(q['mean']*3.28,1)}ft L{q['L']} in2 {q.get('in2')} mv {0 if t=='now' else round(q['mv']*3.28)}ft nbr {tot:.1f} | "+' '.join(f"{b}:"+','.join(f"{c}{v[0]}({v[1]:+.0f},{v[2]:+.0f};{v[3]})" for c,v in r.items()) for b,r in row.items()))
        print('\n'.join(s),flush=True); out[n]=w; json.dump(out,open(f'{os.environ.get("TAG","nb")}{i}.json','w'))
