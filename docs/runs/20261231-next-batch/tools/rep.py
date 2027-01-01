from edge import *
from shapely.ops import unary_union
from shapely.affinity import affine_transform as AT
from shapely.geometry.polygon import orient
def toUV(l,G):
    a,b,d=map(merc,l['a']); M=np.linalg.inv(np.array([b-a,d-a]).T); t=-M@a
    return AT(G,[M[0,0],M[0,1],M[1,0],M[1,1],t[0],t[1]])
def R_(ex=()): return [layer(k) for k in REV if name(k) not in ex and not name(k).startswith('65')]
def repair(base,desired,neigh,keep=(),gap=.4):
    """desired: uv ring on base plane. Subtract displayed neighbours, then add back keep rings."""
    G=to_ground(base,Polygon(desired)).intersection(to_ground(base,box(0,0,1,1)))
    N=unary_union([g(x).buffer(-gap,join_style=2) for x in neigh if g(x,False).intersects(G)])
    P=G.difference(N)
    K=[to_ground(base,Polygon(k)).intersection(G) for k in keep]
    P=unary_union([P.buffer(-1.3,join_style=2).buffer(1.3,join_style=2)]+K).buffer(.02,join_style=2)
    ps=sorted(getattr(P,'geoms',[P]),key=lambda p:-p.area); big=ps[0]
    lost=[round(p.area*.56) for p in ps[1:]]
    holes=[round(Polygon(i).area*.56) for i in big.interiors]
    p=Polygon(big.exterior).simplify(.25); uv=toUV(base,p)
    ring=[[round(min(1,max(0,x)),6),round(min(1,max(0,y)),6)] for x,y in list(uv.exterior.coords)[:-1]]
    assert Polygon(ring).is_valid
    print(name(base['key']),'vertices',len(ring),'dropped pieces m2',[x for x in lost if x>1],'filled holes',holes)
    return dict(base,k=ring,pb=False)
def bx(w,h,x0,y0,x1,y1): return [(x0/w,y0/h),(x1/w,y0/h),(x1/w,y1/h),(x0/w,y1/h)]
def px(w,h,pts): return [(x/w,y/h) for x,y in pts]
def reg(r): return [0,0,1,1] if not r or r=='full' else [float(v)/100 for v in r[4:].split(',')]
def fullplane(n):
    """Same georeferencing re-expressed on the whole scan, so the sheet does not move."""
    l=layer(key(n)); m=reg(l['r'])
    a=[uv2ll(l,((u-m[0])/m[2],(v-m[1])/m[3])) for u,v in((0,0),(1,0),(0,1))]
    return layer(key(n),r='full',a=[[float(x) for x in p] for p in a],k=None,pb=False)
