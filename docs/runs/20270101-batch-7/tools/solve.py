"""True-scale slide and turn from lot lines, zone by zone. Prints feet left in each zone. Zones whose answer is not distinct are ignored."""
from blk import *
from std import std
from shapely.geometry import LineString
def prep(n,l,nx=4,ny=5):
    E=lines(n); a,b,d=map(merc,l['a']); F=np.linalg.inv(np.array([b-a,d-a]).T); S=[]
    for s in getattr(E,'geoms',[E]):
        c=np.array(s.coords)
        for p,q in zip(c[:-1],c[1:]):
            L=np.hypot(*(q-p))
            if L<5*K: continue
            t=abs((q-p)/L); i=0 if t[1]>.95 else 1 if t[0]>.95 else None
            if i is None: continue
            w=np.linspace(0,1,max(2,int(L/.8)))[:,None]; S.append((i,p+(q-p)*w))
    return S
def zones(l,S,rng,nx=4,ny=5,step=.3):
    D=D_(l);H,Wd=D.shape;a,b,d=map(merc,l['a']);M=np.linalg.inv(np.array([b-a,d-a]).T);mp=np.hypot(*(b-a))/Wd/K; B={}
    for i,p in S:
        uv=(p-a)@M.T
        for zx,zy in set(map(tuple,np.floor(uv*[nx,ny]).astype(int))):
            if 0<=zx<nx and 0<=zy<ny:
                k=(np.floor(uv*[nx,ny]).astype(int)==[zx,zy]).all(1)&(uv>.02).all(1)&(uv<.975).all(1)
                if k.any(): B.setdefault((i,zx,zy),[]).append(p[k])
    R=np.arange(-rng,rng+.01,step); out=[]
    for (i,zx,zy),P in B.items():
        p=np.concatenate(P)
        if len(p)<50: continue
        sc=[]
        for x in R:
            dv=np.array([x,0]) if i==0 else np.array([0,-x]); j=np.clip(((p-dv*K-a)@M.T*[Wd,H]).round().astype(int),0,[Wd-1,H-1]); sc.append(np.minimum(D[j[:,1],j[:,0]]*mp,1.5).mean())
        sc=np.array(sc); j=sc.argmin(); far=sc[np.abs(R-R[j])>1.5].min(); edge=abs(R[j])>rng-.5
        out.append(dict(i=i,z=(zx,zy),off=R[j],s=sc[j],gap=far-sc[j],n=len(p),c=((p-a)@M.T).mean(0),ok=sc[j]<.75 and far-sc[j]>.12 and not edge))
    return out
def solve_(n,l,S,it=(9,7,5,4,3),verb=False):
    H_=1.18
    for r in it:
        Z=[z for z in zones(l,S,r) if z['ok']]
        if len(Z)<5: return l,Z
        sz=np.hypot(*(merc(l['a'][1])-merc(l['a'][0])))/K
        A=np.array([[1,0,(z['c'][1]-.5)*H_*sz] if z['i']==0 else [0,1,(z['c'][0]-.5)*sz] for z in Z]); y=np.array([z['off'] for z in Z]); w0=np.array([min(z['gap'],.6)*min(z['n'],400)/400 for z in Z]); w=w0.copy()
        for _ in range(30): 
            x=np.linalg.lstsq(A*np.sqrt(w)[:,None],y*np.sqrt(w),rcond=None)[0]; e=abs(y-A@x); w=w0/np.maximum(e,.4)
        t=x[2]; a,b,d=map(merc,l['a']); c=(b+d)/2; co,si=math.cos(-t),math.sin(-t); Rm=np.array([[co,-si],[si,co]]); f=lambda p:(lambda X:[math.degrees(2*math.atan(math.exp(-X[1]/6378137))-math.pi/2),math.degrees(X[0]/6378137)])(Rm@(p-c)+c+np.array([x[0],-x[1]])*K); l=dict(l,a=[f(p) for p in(a,b,d)])
    return l,zones(l,S,9)
def show(n,l,Z):
    a,b,_=map(merc,l['a']); u=b-a; Q=[z for z in Z if z['ok']]; e=np.abs([z['off'] for z in Q])*3.28; print(f"== {n} turn {math.degrees(math.atan2(u[1],u[0])):+.2f} zones {len(Q)} mean {e.mean():.1f} median {np.median(e):.1f} ft")
    for i in(0,1): 
        print('  ','east-west' if i==0 else 'north-south'); 
        for y in range(5): print('     ',' '.join(next(('%+4.0f%s'%(z['off']*3.28,' ' if z['ok'] else '?') for z in Z if z['i']==i and z['z']==(x,y)),'  .  ') for x in range(4)))
if __name__=='__main__':
    n=sys.argv[1]; l0=base(n); fetch([l0]); S=prep(n,l0); show(n+' NOW',l0,zones(l0,S,9)); best=[]
    st=[std(l0)]+[dict(l0,a=o['a']) for o in W.get(n,{}).get('opts',[])] if l0['r']=='full' else [std(l0)]
    sc=lambda Z:sum(min(z['gap'],.6)*min(z['n'],400)/400*max(0,1-abs(z['off'])/2) for z in Z if z['ok'])
    for s in st:
        l,Z=solve_(n,s,S); best.append((sc(Z),l,Z))
    best.sort(key=lambda t:-t[0]); print('now score %.2f'%sc(zones(l0,S,9)),'fits',[round(b[0],2) for b in best],'apart ft',[round(float(np.hypot(*(merc(b[1]['a'][0])-merc(best[0][1]['a'][0]))))/K*3.28) for b in best])
    l,Z=best[0][1:]; show(n+' TRUE SCALE',l,Z); d=(merc(l['a'][0])-merc(l0['a'][0]))/K*3.28; print('   NW corner moves E %+.0f S %+.0f ft'%tuple(d)); json.dump([b[1]['a'] for b in best],open(f'sv_{n}.json','w'))
