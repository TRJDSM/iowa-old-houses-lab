from cut import *
N=json.load(open('N.json')); B=after(N); A=now(); G=[(name(x['key']),g(x,False)) for x in B]; O=dict((name(x['key']),g(x,False)) for x in A); ids=[n for n in N]
for n in ids:
    for m,q in G:
        if m!=n and (m not in ids or m>n):
            a=dict(G)[n].intersection(q).area*.56
            if a>6: b=O.get(n); print('overlap',n,m,round(a),'was',round(b.intersection(O[m]).area*.56) if b is not None and m in O else '-')
U=unary_union([x for _,x in G]); V=unary_union(list(O.values())); L=V.difference(U)
for z in getattr(L,'geoms',[L]):
    if z.area*.56>6: c=z.representative_point(); print('newly uncovered',round(z.area*.56),[(n,tuple(round(v*100) for v in toUV(base(n),Polygon([c,(c.x+1,c.y),(c.x,c.y+1)])).exterior.coords[0])) for n in ids if g(N[n],False).distance(c)<15])
for i in [r for p_ in getattr(U,'geoms',[U]) for r in p_.interiors]:
    i=Polygon(i)
    if 3<i.area*.56<3000 and any(g(N[n],False).distance(i)<3 for n in ids): c=i.representative_point(); print('hole',round(i.area*.56),[(n,tuple(round(v*100) for v in toUV(base(n),Polygon([c,(c.x+1,c.y),(c.x,c.y+1)])).exterior.coords[0])) for n in ids if g(N[n],False).distance(i)<3])
