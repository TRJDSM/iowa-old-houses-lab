"""Post-selection stress tests only. Continuous ink coordinates in north-up series."""
from common import *
from score import stats
def pos(label,q,test):
    n=int(label[:2])
    anchors=a[n] if n!=64 else next(s['a'] for s in read('../../data/baseline-1901.json')['sheets'] if s['id'].endswith('-0064') and s['part']=='n')
    if n==73:anchors=anc[best]
    if n==63 and test:anchors=local('trial.json')['63']
    if n in (64,66):
        u,v=np.array(q)/([2817,2400] if n==64 else [2400,2817])
        return viewer_web(anchors,[v,1-u] if n==64 else [u,v])
    return viewer_web(anchors,uv(n,q))
def run():
    pairs=[
      ('Clark14SW','63',[1349,137],'73',[818,2582]),('Clark14SE','63',[1454,137],'73',[923,2582]),
      ('Clark13SW','63',[2737,142],'73',[2188,2574]),
      ('Forest pipe','63',[2757,1546],'69',[123,1585]),('Forest DH','63',[2774,1580],'69',[139,1630]),
      ('1320 14th NW wall','63',[1430,2215],'64n',[1437,87]),
      ('1320 14th street edge','63',[1548,2212],'64n',[1555,81]),
      ('Mary 11 SE','69',[1586,2722],'66',[203,102]),('Mary 10 SW','69',[2188,2722],'66',[816,107]),
      ('Mary 11 DH','69',[1571,2614],'66',[195,39]),('Mary 10 DH','69',[2278,2620],'66',[927,50])]
    records={}
    for link,n,p,m,q in pairs:
        E=[ft(pos(n,p,t))-ft(pos(m,q,t)) for t in (False,True)]
        records[link]=dict(picks=[n,p,m,q],EN=E)
        print(link,np.round(np.linalg.norm(E,axis=1),1))
    houses={}
    for n,addr,q in [('63','1329 HARRISON AVE',[1824,630]),('63','1327 HARRISON AVE',[1903,625]),
        ('63','1338 HARRISON AVE',[1706,952]),('63','1342 HARRISON AVE',[1589,958]),
        ('63','1314 HARRISON AVE',[2224,968]),('69','1439 13TH ST',[237,506]),
        ('69','1421 11TH ST',[1705,761]),('69','1424 10TH ST',[2070,786])]:
        lat,lon,yr,_=next(p for p in pins if p[3]==addr)
        w=ll([lon,lat])
        preds=[pos(n,q,t) for t in (False,True)]
        lots=[i for i,v in par.items() if Polygon(v).contains(Point(pix(w))) and Polygon(v).area<50000]
        hits=[[i for i in lots if Polygon(par[i]).contains(Point(pix(z)))] for z in preds]
        houses[addr]=dict(sheet=n,year=yr,pick=q,pinLots=lots,hits=hits,ENtoPin=[ft(z)-ft(w) for z in preds])
        print(addr,lots,hits,np.round(np.linalg.norm(houses[addr]['ENtoPin'],axis=1),1))
    record('continuity.json',dict(pairs=records,houses=houses))
if __name__=='__main__':run()
