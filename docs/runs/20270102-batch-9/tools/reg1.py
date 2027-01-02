"""Position a 1901 page with old maps as witnesses.
1. Each old page is first lined up to the truth we already have: approved 1901 pages around it, and today's lot lines. It gets its own slide and turn.
2. The 1901 page is compared with the corrected old page, window by window (80 m windows).
3. All windows are combined in one true-scale slide and turn. Windows that disagree are reported, not hidden."""
from wit import *
from std import std
from fit import parcels
from shapely.geometry import shape,Point
from PIL import ImageFilter
S_=.3
# page 10 holds two separate drawings; only one is used at a time. TR: absolute page turns to search (downtown grid is about -14.7)
MK={'10a':[[.03,.03],[.572,.03],[.572,.965],[.03,.965]],'10b':[[.605,.03],[.97,.03],[.97,.965],[.605,.965]]}
# hand start points read off the pictures (turn, E ft, N ft); they only say where to look first
SEED={'14':[(-5,-28,-91),(-4.5,-28,-91)],'10a':[(-2.5,-20,-45),(-3.5,-20,-45)],'1':[(-.5,0,-31),(-.5,-4,0)]}
TR={k:(-18,-11) for k in('1','4','10a','10b','14')}
def feat(im):
    a=np.asarray(im.convert('L')).astype(np.int16); h=np.asarray(im.convert('L').filter(ImageFilter.BoxBlur(10))).astype(np.int16); return Image.fromarray((((a<h-28))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0))
class Fr:
    """square ground frame"""
    def __init__(s,ll,span): s.ll=ll; s.px=int(span/S_); s.span=s.px*S_; s.k=1/math.cos(math.radians(ll[0])); s.mpp=S_*s.k; s.o=merc(ll)-s.px*s.mpp/2
    def xy(s,m): return (np.array(m)-s.o)/s.mpp
    def inv(s,p): return np.array(p)*s.mpp+s.o
def valid(im): return im.info['al']
def rast(G,fr):
    m=Image.new('L',(fr.px,fr.px),0); d=ImageDraw.Draw(m)
    for p in getattr(G,'geoms',[G]):
        if p.geom_type=='Polygon':
            d.polygon([tuple(fr.xy(q)) for q in p.exterior.coords],fill=1)
    return np.asarray(m)>0
def field(FA,VA,FB,VB,fr,w=80,st=45,rng=24,zmin=5.5,rat=.8):
    """slide of A (E,N metres) that lands it on B, per window"""
    n=int(w/S_); r=int(rng/S_); s=int(st/S_); out=[]; A=FA.astype(np.float32)/255; B=FB.astype(np.float32)/255
    yy,xx=np.ogrid[-r:r+1,-r:r+1]
    for y in range(r,fr.px-n-r,s):
        for x in range(r,fr.px-n-r,s):
            va=VA[y:y+n,x:x+n]; vb=VB[y-r:y+n+r,x-r:x+n+r]
            if va.mean()<.5 or (va&VB[y:y+n,x:x+n]).mean()<.5: continue
            a=(A[y:y+n,x:x+n]*va); b=B[y-r:y+n+r,x-r:x+n+r]*vb
            if a.mean()<.01 or b.mean()<.008: continue
            m=va.astype(np.float32); a=np.where(va,a-a[va].mean(),0); H=b.shape; q=lambda u:np.fft.rfft2(u,H)
            c=np.fft.irfft2(q(b)*np.conj(q(a)),H)[:2*r+1,:2*r+1]; e=np.fft.irfft2(q(b*b)*np.conj(q(m)),H)[:2*r+1,:2*r+1]; f=np.fft.irfft2(q(b)*np.conj(q(m)),H)[:2*r+1,:2*r+1]
            R=c/np.sqrt(np.maximum(e-f*f/m.sum(),1e-3)*(a*a).sum()); j=np.unravel_index(R.argmax(),R.shape); d=(yy-(j[0]-r))**2+(xx-(j[1]-r))**2>(3/S_)**2; sd=R.std(); z=(R[j]-R.mean())/sd; zr=(R[d].max()-R.mean())/sd
            out.append(dict(E=(j[1]-r)*S_,N=-(j[0]-r)*S_,z=float(z),riv=float(zr),r=float(R[j]),m=fr.inv((x+n/2,y+n/2)).tolist(),ok=bool(z>zmin and zr<rat*z and max(abs(j[0]-r),abs(j[1]-r))<r-2)))
    return out
def rigid(P,it=25,turn=True):
    """robust E,N,turn: P list of (merc centre, E, N, weight). returns f(m)->(E,N), turn deg, residuals"""
    M=np.array([p[0] for p in P]); c=M.mean(0); X=(M-c)/K; d=np.array([[p[1],p[2]] for p in P]); w0=np.array([p[3] for p in P]); w=w0.copy()
    # merc y runs down; turn t: dE=-t*Ydown.. solve generic
    for _ in range(it):
        A=[];b=[];W=[]
        for (x,y),(e,n),q in zip(X,d,w): A+=[[1,0,y if turn else 0],[0,1,x if turn else 0]]; b+=[e,n]; W+=[q,q]
        A=np.array(A);b=np.array(b);W=np.sqrt(np.array(W))[:,None]; p=np.linalg.lstsq(np.r_[A*W,[[0,0,1e-3]]],np.r_[b*W[:,0],0],rcond=None)[0]
        e=np.hypot(*(d-np.c_[p[0]+p[2]*X[:,1],p[1]+p[2]*X[:,0]]).T); w=w0/np.maximum(e,.6)
    f=lambda m:(lambda x:np.array([p[0]+p[2]*x[1],p[1]+p[2]*x[0]]))((np.array(m)-c)/K)
    return f,math.degrees(p[2]),e
def apply(l,f):
    g_=lambda p:(lambda x:[math.degrees(2*math.atan(math.exp(-x[1]/6378137))-math.pi/2),math.degrees(x[0]/6378137)])(merc(p)+f(merc(p))*[1,-1]*K); return dict(l,a=[g_(p) for p in l['a']])
MSK={y:[(f['properties']['layer'].split('_',4)[-1],unary_union([Polygon([(math.radians(q[0])*6378137,-math.log(math.tan(math.pi/4+math.radians(q[1])/2))*6378137) for q in r[0]]).buffer(0) for r in ([f['geometry']['coordinates']] if f['geometry']['type']=='Polygon' else f['geometry']['coordinates'])])) for f in json.load(open(ROOT+f'data/{y}/masks.geojson'))['features']] for y in('1891','1957')}
def lots_img(fr,tag):
    f=f'parc_r_{tag}.json'; c=[fr.inv(q) for q in((0,0),(fr.px,0),(0,fr.px))]; ll=[(math.degrees(2*math.atan(math.exp(-y/6378137))-math.pi/2),math.degrees(x/6378137)) for x,y in c]
    P=parcels([dict(a=ll)],'r_'+tag); im=Image.new('L',(fr.px,fr.px),0); d=ImageDraw.Draw(im)
    for p in P:
        for q in getattr(p,'geoms',[p]): d.line([tuple(fr.xy(z)) for z in q.exterior.coords],fill=255,width=2)
    return im.filter(ImageFilter.GaussianBlur(1.0)),unary_union([p.buffer(6) for p in P])
def sh_(l,E,N):
    f=lambda p:(lambda x:[math.degrees(2*math.atan(math.exp(-x[1]/6378137))-math.pi/2),math.degrees(x[0]/6378137)])(merc(p)+np.array([E,-N])*K)
    return dict(l,a=[f(p) for p in l['a']])
FX=json.load(open('fix.json')) if os.path.exists('fix.json') else {}
def fixn(x):
    n=name(x['key'])
    if n not in FX: return x
    b0=dict(layer(key(n)),k=None,pb=False); b0=dict(b0,a=FX[n]['old']); q=lambda ll:(lambda u:[float(v) for v in uv2ll(dict(b0,a=FX[n]['new']),u)])(toUV(b0,Polygon([merc(ll),np.array(merc(ll))+[1,0],np.array(merc(ll))+[0,1]])).exterior.coords[0]); return dict(x,a=[q(p) for p in x['a']])
def setup(n,ex=(),pad=150,l=None):
    l=dict(l or base(n),pb=False,k=None); fetch([l]); s0=std(l); G=g(s0,False); x0,y0,x1,y1=G.bounds; c=((x0+x1)/2,(y0+y1)/2); ll=(math.degrees(2*math.atan(math.exp(-c[1]/6378137))-math.pi/2),math.degrees(c[0]/6378137)); fr=Fr(ll,max(x1-x0,y1-y0)/K+2*pad)
    O=box(*fr.o,*(fr.o+fr.px*fr.mpp)); AP=[fixn(x) for x in now() if g(x,False).intersects(O) and name(x['key']) not in(n,*ex)]; fetch(AP); return l,s0,fr,AP
def run(n,ex=(),verb=True,l=None,raw=False,eds=('1891','1957'),lots=True,wide=True,start=None,check=False):
    l,s0,fr,AP=setup(n,ex,l=l); ap=render(AP,fr.ll,fr.span,fr.px); Fa,Va=np.asarray(feat(ap)),rast(unary_union([g(x).buffer(-1) for x in AP]),fr) if AP else np.zeros((fr.px,fr.px),bool)
    LI,LU=lots_img(fr,n); LV=rast(LU,fr); LF=np.asarray(LI); T={}; rep={}
    ms=dict(s0,k=MK.get(n,[[.03,.03],[.97,.03],[.97,.965],[.03,.965]]))
    def tr(s): i=render([dict(ms,a=s['a'])],fr.ll,fr.span,fr.px); return np.asarray(feat(i)),rast(g(dict(ms,a=s['a']),False),fr)
    WI={y:(lambda i:(np.asarray(feat(i)),valid(i)))(old(y,fr.ll,fr.span,fr.px)) for y in eds}
    # step 1: each old page to the truth
    PF={}
    for y in eds:
        F,V=WI[y]
        for nm_,Q in MSK[y]:
            if not Q.intersects(g(s0,False)): continue
            q=rast(Q.buffer(-2),fr)
            if (q&V).sum()*S_*S_<3000: continue
            A=[dict(w,src='1901') for w in field(F,V&q,Fa,Va,fr,w=70,st=35)]; B=[dict(w,src='lots') for w in field(F,V&q,LF,LV,fr,w=90,st=45,rng=14,zmin=5,rat=.75)] if lots else []
            P=[w for w in A+B if w['ok']]
            if len([w for w in P if w['src']=='1901'])+len([w for w in P if w['src']=='lots'])<3: rep[(y,nm_)]=f'{len(P)} windows, not enough'; continue
            f,t,e=rigid([(w['m'],w['E'],w['N'],1. if w['src']=='1901' else .5) for w in P],turn=len(P)>4); good=e<2.5
            cent=[np.median([v for v,w in zip(e,P) if w['src']==s]) if any(w['src']==s for w in P) else None for s in('1901','lots')]
            PF[(y,nm_)]=(Q,f,e,P); rep[(y,nm_)]=f"{sum(w['src']=='1901' for w in P)} windows on approved 1901 (median miss {cent[0] and round(cent[0]*3.28,1)} ft), {sum(w['src']=='lots' for w in P)} on lots ({cent[1] and round(cent[1]*3.28,1)} ft), {good.sum()} agree; turn {t:+.2f}"
    # step 2, 3: iterate the page
    s=s0
    top=[]
    if wide:
        D_=4; H=fr.px//D_; half=lambda a:np.asarray(Image.fromarray(a).resize((H,H),Image.BOX)).astype(np.float64); R2=int(60/(D_*S_)); cv=[]
        W8={y:np.zeros((fr.px,fr.px),np.float32) for y in eds}; U8={y:np.zeros((fr.px,fr.px),bool) for y in eds}
        for (y,nm_),(Q,f,_,_) in PF.items():
            A=np.array([f(fr.inv(q))*[1,-1]/S_ for q in((0,0),(fr.px,0),(0,fr.px))]); ax=(A[1]-A[0])/fr.px; ay=(A[2]-A[0])/fr.px
            co=[1-ax[0],-ay[0],-A[0][0],-ax[1],1-ay[1],-A[0][1]]; F,V=WI[y]; q=rast(Q.buffer(-2),fr)&V
            i=np.asarray(Image.fromarray((F*q).astype('uint8')).transform((fr.px,)*2,Image.AFFINE,co,Image.BILINEAR)); v=np.asarray(Image.fromarray((q*255).astype('uint8')).transform((fr.px,)*2,Image.AFFINE,co))>127
            W8[y]=np.maximum(W8[y],i); U8[y]|=v
        src={'1901':(Fa,Va),'lots':(LF,LV),**{y:(W8[y],U8[y]) for y in eds}}
        for k,(F,V) in src.items():
            if V.sum()*S_*S_>4000: cv.append((k,half(np.where(V,F,0).astype(np.float32)/255),half(V.astype(np.float32))))
        best=[]
        an=math.degrees(math.atan2(*(merc(s0['a'][1])-merc(s0['a'][0]))[::-1]))
        for tu in (np.arange(-3,3.01,.5) if n not in TR else np.arange(TR[n][0]-an,TR[n][1]-an+.01,.5)):
            st=std(s0,math.radians(tu)); Ft,Vt=tr(st); a0=half(Ft.astype(np.float32)/255); v0=half(Vt.astype(np.float32)); SH2=(H+2*R2,)*2; fq=lambda u:np.fft.rfft2(u,SH2); Z={}
            fa,fv,fa2=np.conj(fq(a0*v0)),np.conj(fq(v0)),np.conj(fq(a0*a0*v0))
            for k,b,vb in cv:
                f3=lambda P,Q_: np.roll(np.fft.irfft2(P*Q_,SH2),(R2,R2),(0,1))[:2*R2+1,:2*R2+1]
                B,Vb,B2=fq(b*vb),fq(vb),fq(b*b*vb); N=np.maximum(f3(Vb,fv),1); sa,sb,sab,saa,sbb=f3(Vb,fa),f3(B,fv),f3(B,fa),f3(Vb,fa2),f3(B2,fv)
                va_,vb_=saa/N-(sa/N)**2,sbb/N-(sb/N)**2; r=(sab/N-sa*sb/N/N)/np.sqrt(np.maximum(va_,2e-3)*np.maximum(vb_,2e-3)); n_=N*(D_*S_)**2
                Z[k]=np.where(n_>2500,r*np.sqrt(n_)/3,0)   # weight by shared ground
            C=sum(Z.values()); best.append((tu,C,Z))
        for _ in range(4):
            i=max(range(len(best)),key=lambda i:best[i][1].max()); tu,C,Z=best[i]; j=np.unravel_index(C.argmax(),C.shape); top.append(dict(turn=float(tu),E=float((j[1]-R2)*D_*S_),N=float(-(j[0]-R2)*D_*S_),score=float(C[j]),by={k:round(float(z[j]),1) for k,z in Z.items()}))
            yy2,xx2=np.ogrid[:2*R2+1,:2*R2+1]; m2=(yy2-j[0])**2+(xx2-j[1])**2<(5/(D_*S_))**2; best=[(t_,np.where(m2,-9,C_),Z_) for t_,C_,Z_ in best]
        rep['wide']=top
        b=top[0]; s=sh_(std(s0,math.radians(b['turn'])),b['E'],b['N'])
    def look(s,full=True):
        Ft,Vt=tr(s); D=[]
        for w in field(Ft,Vt,Fa,Va,fr,w=60,st=30 if full else 45,rng=12,zmin=5.5): D.append(dict(w,src='next page'))
        for w in (field(Ft,Vt,LF,LV,fr,w=90,st=45 if full else 60,rng=12,zmin=5,rat=.75) if lots else []): D.append(dict(w,src='lots'))
        for (y,nm_),(Q,f,_,_) in PF.items():
            q=rast(Q.buffer(-2),fr); F,V=WI[y]
            for w in field(Ft,Vt,F,V&q,fr,w=70,st=35 if full else 50,rng=12,zmin=5.5):
                d=f(w['m']); D.append(dict(w,E=w['E']+d[0],N=w['N']+d[1],src=y+' '+nm_))
        return [w for w in D if w['ok']]
    if wide:
        C=[dict(turn=t,E=e/3.28,N=n_/3.28,score=0,by={'hand':1}) for t,e,n_ in SEED.get(n,[])]+top; res=[]
        for b in C[:5]:
            s_=sh_(std(s0,math.radians(b['turn'])),b['E'],b['N']); G=look(s_,False)
            if len(G)<3: res.append((0,s_,b)); b['agree']=f'0/{len(G)}'; continue
            f,t,e=rigid([(w['m'],w['E'],w['N'],.5 if w['src']=='lots' else 1.) for w in G],turn=len(G)>5); c=sum((.3 if w['src']=='lots' else 1) for w,q in zip(G,e) if q<2.5); b['agree']=f'{c:.1f}/{len(G)}'; res.append((c,s_,b))
        m_=max(range(len(res)),key=lambda i:res[i][0]); s=res[m_][1]; res[m_][2]['agree']+=' CHOSEN'; rep['wide']=C[:5]
    if start: s=std(dict(s0,a=start))
    if check: return dict(n=n,G=look(s),rep=rep)
    for it in range(3):
        G=look(s)
        if raw: return G
        if len(G)<4: return dict(n=n,a=s['a'],fail=f'{len(G)} windows',rep=rep,s0=s0,fr=fr,l=l)
        WT={'lots':.5}; f,t,e=rigid([(w['m'],w['E'],w['N'],WT.get(w['src'],1.)) for w in G]); s2=std(apply(s,f)); mv=max(np.hypot(*(merc(a)-merc(b)))/K for a,b in zip(s2['a'],s['a'])); s=s2
        if mv<.25 and it: break
    for w,q in zip(G,e): w['e']=float(q); w['uv']=[float(v) for v in np.array(toUV(s,Polygon([w['m'],np.array(w['m'])+[1,0],np.array(w['m'])+[0,1]])).exterior.coords[0])]
    return dict(n=n,a=s['a'],rep=rep,W=G,s0=s0,fr=fr,l=l,PF={k:None for k in PF})
def show(r,truth=None):
    print('=====',r['n']); [print('   ',k[0],k[1],':',v) for k,v in r['rep'].items() if k!='wide' and 'not enough' not in v]; [print('   wide search: turn %+.1f E %+.0f N %+.0f ft score %.1f'%(t['turn'],t['E']*3.28,t['N']*3.28,t['score']),t['by'],'agree',t.get('agree')) for t in r['rep'].get('wide',[])]
    if 'fail' in r: print('  FAILED',r['fail']); return
    for s in sorted({w['src'] for w in r['W']}):
        q=[w for w in r['W'] if w['src']==s]; e=np.array([w['e'] for w in q])*3.28; d=np.median([[w['E'],w['N']] for w in q],0)*3.28; print(f"  {s:28s} {len(q):3d} windows, median miss {np.median(e):5.1f} ft, {int((e<8).sum())} within 8 ft; bias E {d[0]:+.0f} N {d[1]:+.0f}")
    l=dict(r['l'],a=r['a']); b=r['l'] if truth is None else dict(r['l'],a=truth); print('  from',('today' if truth is None else 'approved'),'corner moves E,N ft',[tuple(round(float(v)) for v in (merc(uv2ll(l,uv))-merc(uv2ll(b,uv)))*[1,-1]*3.28/K) for uv in((0,0),(1,0),(0,1),(1,1))])
if __name__=='__main__':
    for n in sys.argv[1:]:
        r=run(n); show(r); json.dump(dict(a=r.get('a'),W=r.get('W'),rep={k if k=='wide' else ' '.join(k):v for k,v in r['rep'].items()}),open(f'r1_{n}.json','w'))
