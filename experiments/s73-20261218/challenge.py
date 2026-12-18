"""Post-choice diagnostic checks only. Never called by solve."""
from score import *
from county import layer
from measure import uv
def place(n,p,mode=best):
    return viewer_web(anc[mode] if n==73 else a[n],uv(n,p))
def audit():
    lots={b['attributes']['OBJECTID']:(b['attributes'],Polygon(pix(ll(b['geometry']['rings'][0])))) for b in layer(100)}
    def lot(p):
        return [[r['PlatID'],r['Block'],r['Lot'],poly.boundary.distance(Point(p))*feet] for r,poly in lots.values() if poly.contains(Point(p))]
    feet=np.linalg.norm(ft(web(np.array([1,0])))-ft(web(np.zeros(2))))
    # Approximate dwelling/body centers by ink, not survey or building IDs.
    houses={}
    for label,p in [('College 1322',[1539,1225]),('College 1304',[1876,1210]),('Norton 1327',[1458,1650]),
          ('Norton 1325',[1570,1655]),('Norton 1321',[1790,1636]),('Norton 1320',[1568,2010]),
          ('Norton 1338',[931,2013]),('west outbuilding',[841,1920]),('large dwelling',[1366,2241]),
          ('rear small',[1958,2396]),('13th north',[2104,2216]),('13th middle',[2104,2314]),('13th south',[2104,2406])]:
        info={}
        for k in ['original',best]:
            q=pix(place(73,p,k))
            info[k]=dict(pixel=q,lot=lot(q))
        houses[label]=dict(xy=p,**info)
        print(label,*[info[k]['lot'] for k in info])
    added={}
    # Inferred limb crossings. Forest N & S at 13th correspond to opposite parcel edges.
    for n,p,oid,t in [(63,[1452.9,423.5],1724891,[587,1145]),(63,[2736.2,428.4],1725155,[1104,1146]),
                    (63,[1450.4,1172],1777991,[588,1436]),(63,[2728,1602.2],1718959,[1105,1606]),
                    (69,[163.4,1509.8],1722895,[1148,1550]),(69,[163.2,1629.8],1722577,[1148,1599])]:
        from measure import vertex
        z=ft(place(n,p))-ft(web(vertex(oid,*t)))
        print(n,p,z.round(1))
        added[str(oid)]=dict(n=n,xy=p,corner=t,EN=z)
    shared={}
    for label,n,p,m,q in [('Forest pipe',63,[2757,1546],69,[123,1585]),('Forest DH',63,[2774,1580],69,[139,1630]),
          ('Washington DH east',73,[2256,132],74,[164,238]),('Washington DH north',73,[2256,132],80,[171,2752]),
          ('Washington SE east',73,[2276,129],74,[182,237]),('Washington SE north',73,[2276,129],80,[197,2752]),
          ('Clark 14 SW',73,[817.8,2581.7],63,[1348.7,137]),('Clark 14 SE',73,[922.8,2581.9],63,[1454.3,136.9]),
          ('Clark 13 SW',73,[2188,2573.9],63,[2737,142.5])]:
        dif={k:ft(place(n,p,k))-ft(place(m,q,k)) for k in ('original',best)}
        print(label,*(round(np.linalg.norm(v),1) for v in dif.values()))
        shared[label]=dict(picks=[[n,p],[m,q]],deltaEN=dif)
    # Parcel-vs-plat frame check at physically homologous block corners, no alignment.
    corner={}
    for n,ids,block in [(73,['1141','1140'],'2'),(63,['1049'],'1')]:
        for i in ([8,9] if n==73 else [1,2]):
            t=O[f'{n}-{i}']['target']
            polys=[p for r,p in lots.values() if r['PlatID'] in ids and r['Block']==block and r['Lot']!='ROW']
            if not polys:continue
            v=min([np.array(x) for poly in polys for x in poly.exterior.coords],key=lambda v:np.linalg.norm(v-t))
            corner[f'{n}-{i}']=dict(pixel=v,deltaEN=ft(web(v))-ft(web(t)))
    print('plat minus 2017',[(k,z['deltaEN'].round(1)) for k,z in corner.items()])
    contacts={}
    for k in ('original',best):
        poly=Polygon(ft(viewer_web(anc[k],[[0,0],[1,0],[1,1],[0,1]])))
        contacts[k]={}
        for s in read('../../data/baseline-1901.json')['sheets']:
            key=s['id']+':'+s.get('part','')
            if key==rec[73]['key']:continue
            b=Polygon(ft(viewer_web(s['a'],s.get('k',[[0,0],[1,0],[1,1],[0,1]]))))
            if poly.distance(b)<30:contacts[k][key]=poly.intersection(b).area
    distance={}
    for k,v in houses.items():
        z=v[best]['pixel']
        E={g:ft(web(o['target']))-ft(web(z)) for g,o in read('reserved.json').items()}
        g=min(E,key=lambda g:np.linalg.norm(E[g]))
        distance[k]=[g,E[g]]
    save('challenge.json',dict(workingPixels='JP2 resized to LOC dimensions, 63 rotated clockwise, parcel seed offset [450,200]',feetPerReferencePixel=feet,
         houses=houses,nearestNewCheckEN=distance,extra=added,shared=shared,countyMinus2017=corner,staticContactSqFt=contacts))
if __name__=='__main__':audit()
