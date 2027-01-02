"""Display edges. Each new sheet owns a polygon given in percent of its whole scan; approved margins are trimmed only inside it."""
from crop import *
import importlib
PL=importlib.import_module(os.environ.get('PLAN','plan1'))
S47=json.loads(re.search(r'const margin47=(.*?);\n?if',html,re.S)[1])['s47']
M47=json.loads(re.search(r'const margin47=(.*?);\n?if',html,re.S)[1]); D65=json.loads(re.search(r'const drawing65=(.*?);\n',html)[1])
L65=[dict(key='g02629190101:02629_01_1901-0065:'+p,a=D65[i]['a'],r='full',k=M47[q],pb=False) for i,(p,q) in enumerate((('a','main'),('i','inset')))]
PCS=json.loads(re.search(r'const displayPieces=(.*?);\n',html)[1]); L65[0]['k']=PCS['main65']['k']; L49=[dict(key='g02629190101:02629_01_1901-0049:w',a=PCS['west49']['a'],r='full',k=PCS['west49']['k'],pb=False)]
L38=[dict(key='g02629190101:02629_01_1901-0038:'+p,a=PCS[q]['a'],r='full',k=PCS[q]['k'],pb=False) for p,q in(('m','mid38'),('w','west38'))]
def base(n):
    if n=='65a': return dict(L65[0],k=None)
    l=L1(n)
    if l['r']=='full': return dict(l,k=None)
    m=reg(l['r']); return dict(l,r='full',k=None,pb=False,a=[[float(x) for x in uv2ll(l,((u-m[0])/m[2],(v-m[1])/m[3]))] for u,v in((0,0),(1,0),(0,1))])
def cur(n):
    if n in('38m','38w'): return L38[n=='38w']
    if n=='65a': return L65[0]
    if n=='47' and key('47') not in ER: return dict(layer(key('47')),k=S47,pb=False)
    return layer(key(n))
def G_(n,pts): return to_ground(base(n),Polygon([(x/100,y/100) for x,y in pts])).buffer(0)
def inplane(a,x,b): return float(toUV(base(b),to_ground(base(a),Polygon([(x/100,.5),(x/100+.001,.5),(x/100,.501)]))).bounds[0])*100
def clean(b,P):
    P=P.buffer(-1.3,join_style=2).buffer(1.35,join_style=2); ps=sorted(getattr(P,'geoms',[P]),key=lambda p:-p.area); big=ps[0]
    if len(ps)>1 and ps[1].area*.56>5: print('   ',name(b['key']),'dropped m2',[round(p.area*.56) for p in ps[1:]])
    if big.interiors: print('   ',name(b['key']),'holes',[round(Polygon(i).area*.56) for i in big.interiors])
    uv=toUV(b,Polygon(big.exterior).simplify(.25)); ring=[[round(min(1,max(0,x)),6),round(min(1,max(0,y)),6)] for x,y in list(uv.exterior.coords)[:-1]]; assert Polygon(ring).is_valid,name(b['key'])
    return dict(b,k=ring,pb=False)
def build():
    O={n:G_(n,p) for n,p in PL.own(inplane).items()}; new={}
    for n,P in O.items():
        b=base(n); P=P.intersection(to_ground(b,box(0,0,1,1)))
        for m in PL.YIELD.get(n,()):
            m,gap=m if isinstance(m,tuple) else (m,.3)
            Q=g(new[m],False) if m in new else O[m] if m in O else g(cur(m)); P=P.difference(Q.buffer(-gap*1.34,join_style=2))
        for q in getattr(PL,'LATE',{}).get(n,()): P=P.difference(g(new[q],False).buffer(-.4,join_style=2))
        new[n]=clean(b,P)
    for m,own in PL.TRIM.items():
        b=cur(m); b=dict(b,a=MV[m]) if m in MV else b; fetch([b]); P=g(b)
        for q in getattr(PL,'GROW',{}).get(m,()): P=P.union(G_(m,q))
        for n in own: P=P.difference(g(new[n],False).buffer(-.3,join_style=2))
        for n,q in getattr(PL,'CUTS',{}).get(m,()): P=P.difference(G_(n,q))
        new[m]=clean(b,P)
    return new
def after(N): ids={l['key'] for l in N.values()}; return [x for x in now() if x['key'] not in ids]+list(N.values())
def now(): return [cur(name(x['key'])) for x in R_()]+L65+L49+L38
if __name__=='__main__':
    N=build(); json.dump(N,open('N.json','w')); fetch(list(N.values())); AA=after(N)
    from concurrent.futures import ThreadPoolExecutor
    for tag,ns,px in PL.SHOTS:
        G=unary_union([g(N[n],False) for n in ns]); x0,y0,x1,y1=G.bounds; c=((x0+x1)/2,(y0+y1)/2); ll=(math.degrees(2*math.atan(math.exp(-c[1]/6378137))-math.pi/2),math.degrees(c[0]/6378137)); near=[x for x in AA if g(x,False).intersects(G.buffer(150))]; fetch(near)
        render(near,ll,max(x1-x0,y1-y0)*.7477+40,px).save(f'out/n_{tag}.png')
