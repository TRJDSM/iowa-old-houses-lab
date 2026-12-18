from common import *
from measure import pick,raster
def prepare():
    # x,y in north-up 2400 series, directions into each ink arm.
    points={
    63:[('westClarkAlley',1711991,481,1343,(75,425,1,-1)),
        ('westClarkAlley',1712014,651,1344,(493,423,1,-1)),
        ('westHarrisonAlley',1712249,481,1621,(72,1135,1,-1)),
        ('westHarrisonAlley',1712077,735,1635,(698,1170,1,1)),
        ('eastHarrisonAlley',1722732,1207,1622,(1873,1138,-1,-1)),
        ('GordonExposedStreet',1722468,1378,1806,(2285,1602,1,1)),
        ('GordonExposedStreet',1722500,1416,1806,(2376,1602,1,1))],
    69:[('westAlley',1723028,1723,1580,(485,1072,1,-1)),
        ('middleAlley',1722615,1989,1581,(1165,1073,-1,-1)),
        ('eastAlley',1722799,2279,1582,(1912,1077,1,1)),
        ('southAlley',1737476,2284,1930,(1910,1961,1,1))]}
    train={};checks={}
    seen={o['parcelOID'] for e in old['entries'] for o in e.get('observations',[])}
    for n in (63,69):
        m=raster(n)
        train[n]=[]
        for i,o in enumerate(rec[n]['observations']):
            key=f'{n}-{i}'
            u=O[key]['uv'] if key in O else o['uv']
            train[n].append(dict(uv=u,group=o['feature'].split('/ ')[1].split()[0],feature=o['feature'],parcel=o['parcelOID'],target=pix(ll(o['lonLat']))))
        checks[n]=[]
        for group,oid,x,y,b in points[n]:
            assert oid not in seen
            v=np.unique(par[oid][np.linalg.norm(par[oid]-[x,y],axis=1)<1],axis=0)
            assert len(v)==1,(oid,v)
            s=pick(m,*b)
            assert np.max(np.abs(np.diff(s,axis=0)))<2,(oid,s)
            checks[n].append(dict(group=group,parcel=oid,target=v[0],strips=s,uv=uv(n,np.mean(s,axis=0))))
    record('training.json',train);record('checks.json',checks)
    record('design.json',dict(id='forest-20261218-A',keys=[rec[n]['key'] for n in (63,69)],
       hashes={p:digest(here/p) for p in ['training.json','checks.json','freeze.py','../s73-20261218/sources.json','../s73-20261218/open.json','../../data/controls/north-screen-01.json']},
       roles='Exposed street corners fit and select. New alley groups score once after choice. Gordon checks exploratory as Forest already seen. Shared Iowa 2017 lineage, related blocks, no absolute independence. No pins, utility symbols or 73 ties in fit.',
       identity='West blocks counted eastward from 16th and 14th. On 69 count north from Forest by 4 standard intervals, south by 3. Test one 50 ft shift. Exclude ambiguous alleys from hard acceptance. Prior 1.5m working pick tolerance plus unknown continuity.',
       rule='Equal street weight, leave whole street out. Compare original, translation, rigid, similarity, then two orthogonal scales with rotation given 63 signed gradient or 69 different Forest/Mary widths. Require at least 2 ft CV RMS gain with no fold >5 ft worse for added complexity. Score best nonoriginal even if original wins. Require distributed fresh improvement and no credible damaging regression. Hold neighbors unchanged.'))
    print(digest(here/'design.json'))
if __name__=='__main__':prepare()
