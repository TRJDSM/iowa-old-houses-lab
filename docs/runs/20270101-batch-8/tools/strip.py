"""Does a strip want its own position? Fit strip alone at true scale; compare errors on it with the whole-page position."""
from solve import *
def strip(n,l0,r,nx=3,ny=8):
    S=prep(n,l0); u0,v0,u1,v1=[x/100 for x in r]
    def zn(l,rng):
        D=D_(l);H,Wd=D.shape;a,b,d=map(merc,l['a']);M=np.linalg.inv(np.array([b-a,d-a]).T);mp=np.hypot(*(b-a))/Wd/K;B={}
        for i,p in S:
            uv=(p-a)@M.T; t=(uv-[u0,v0])/[u1-u0,v1-v0]; ok=((t>0)&(t<1)).all(1); q=np.floor(t*[nx,ny]).astype(int)
            for z in set(map(tuple,q[ok])): B.setdefault((i,)+z,[]).append(p[ok&(q==z).all(1)])
        R=np.arange(-rng,rng+.01,.25); out=[]
        for (i,zx,zy),P in B.items():
            p=np.concatenate(P)
            if len(p)<25: continue
            sc=[]
            for x in R:
                dv=np.array([x,0]) if i==0 else np.array([0,-x]); j=np.clip(((p-dv*K-a)@M.T*[Wd,H]).round().astype(int),0,[Wd-1,H-1]); sc.append(np.minimum(D[j[:,1],j[:,0]]*mp,1.5).mean())
            sc=np.array(sc);j=sc.argmin();far=sc[np.abs(R-R[j])>1.5].min(); out.append(dict(i=i,z=(zx,zy),off=R[j],s=sc[j],gap=far-sc[j],n=len(p),c=((p-a)@M.T).mean(0),ok=sc[j]<.6 and far-sc[j]>.15 and abs(R[j])<rng-.4))
        return out
    def fit(l):
        for rg in(5,4,3,3):
            Z=[z for z in zn(l,rg) if z['ok']]
            if len(Z)<4: return l
            sz=np.hypot(*(merc(l['a'][1])-merc(l['a'][0])))/K; c0=np.array([(u0+u1)/2,(v0+v1)/2])
            A=np.array([[1,0,(z['c'][1]-c0[1])*1.18*sz] if z['i']==0 else [0,1,(z['c'][0]-c0[0])*sz] for z in Z]); y=np.array([z['off'] for z in Z]); w0=np.array([min(z['gap'],.6)*min(z['n'],200)/200 for z in Z]); w=w0
            for _ in range(30): x=np.linalg.lstsq(A*np.sqrt(w)[:,None],y*np.sqrt(w),rcond=None)[0]; w=w0/np.maximum(abs(y-A@x),.4)
            a,b,d=map(merc,l['a']); c=a+c0[0]*(b-a)+c0[1]*(d-a); t=x[2]; co,si=math.cos(-t),math.sin(-t); Rm=np.array([[co,-si],[si,co]]); f=lambda p:(lambda X:[math.degrees(2*math.atan(math.exp(-X[1]/6378137))-math.pi/2),math.degrees(X[0]/6378137)])(Rm@(p-c)+c+np.array([x[0],-x[1]])*K); l=dict(l,a=[f(p) for p in(a,b,d)])
        return l
    l=fit(l0); T=lambda Z:(len(Z),round(float(np.mean([abs(z['off']) for z in Z]))*3.28,1)) if Z else None
    def line(l,i): return ' '.join('%+.0f@%d,%d'%(z['off']*3.28,z['c'][0]*100,z['c'][1]*100) for z in sorted(zn(l,7),key=lambda z:(z['z'][0],z['z'][1])) if z['ok'] and z['i']==i)
    for t,x in(('whole',l0),('alone',l)): Z=[z for z in zn(x,7) if z['ok']]; print(' ',t,T(Z),'\n     E',line(x,0),'\n     N',line(x,1))
    a,b=map(merc,l['a'][:2]);p,q=map(merc,l0['a'][:2]); an=lambda u:math.degrees(math.atan2(u[1],u[0])); mv=lambda uv:[round(float(v)*3.28/K) for v in (merc(uv2ll(l,uv))-merc(uv2ll(l0,uv)))*[1,-1]]; print('   extra turn %+.2f deg; top moves E,N'%(an(b-a)-an(q-p)),mv(((u0+u1)/2,v0)),'bottom',mv(((u0+u1)/2,v1)))
    return l
if __name__=='__main__':
    n,i,*rs=sys.argv[1:]; l0=dict(base(n),a=json.load(open(f'sv_{n}.json'))[int(i)]) if i!='now' else base(n); fetch([l0])
    for r in rs: print('==',n,r); strip(n,l0,[float(x) for x in r.split(',')])
