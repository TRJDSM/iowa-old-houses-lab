from north import *
from shapely.geometry import Point
def mask(k,rect):
    x,y,X,Y=rect
    return [uv(k,i,l) for i,l in [(x,y),(X,y),(X,Y),(x,Y)]]
def example(b,trial,refine=False):
    A=ImagePlane(s67,mask('67',[28,32,2345,2788]))
    B=ImagePlane(b,mask('49',[31,30,2355,2781]))
    # 67 supplies block 2 above the lot line. 49 supplies the shed side
    # and geography below the cross alley. Turn down the middle of 6th.
    route=[[-60,2618],[819,2618],[819,2632],[1560,2632],[1560,3000]]
    if refine:route=[[-60,2623],[819,2623],[819,2649],[1560,2649],[1560,3000]]
    line=A.xy(np.array(route)/[2400,2817])
    ka,kb=partition(A,B,line,A.xy(uv('67',500,2590)))
    L=ImagePlane(s67,ka);R=ImagePlane(b,kb)
    common=A.face.intersection(B.face)
    if refine:
        # Keep exact ownership separately. One source-pixel allowance for integer
        # Leaflet rounding on this reviewed path only, never a geographic fit.
        tol=np.linalg.norm(A.xy(uv('67',1,0))-A.xy([0,0]))
        bleed=B.face.intersection(R.face.buffer(tol,join_style='mitre'))
        kb=B.ring(bleed)
        trial+="-1px"
    for plane,k,pts in [(L,'67',[(204,2570),(683,2550),(463,2500),(1670,2720)]),(R,'49',[(918,199),(1075,161),(1360,212),(1203,156),(1710,176)])]:
        for x,y in pts:assert plane.face.contains(Point(plane.xy(uv(k,x,y)))),(k,x,y)
    metrics={}
    if refine:
        drawA=ImagePlane(s67,ka).face;drawB=ImagePlane(b,kb).face
        metrics=dict(ownershipUV=[L.ring(L.face),R.ring(R.face)],renderAllowanceFt2=round(Polygon(ft(np.array(drawA.intersection(drawB).exterior.coords))).area,2),
                     renderUncoveredM2=A.face.union(B.face).difference(drawA.union(drawB)).area)
    return dict(**metrics,model=trial,areaApproxFt2=round(Polygon(ft(np.array(common.exterior.coords))).area),
      clip67=ka,clip49=kb,route67=route,remainingAreaErrorM2=L.face.union(R.face).symmetric_difference(A.face.union(B.face)).area,duplicateM2=L.face.intersection(R.face).area)
if __name__=='__main__':
    m=load('north.json')
    for n in ['approved','similarity']:
        d=example(m[n]['anchors'],n)
        print(n,d['areaApproxFt2'],d['duplicateM2'],d['remainingAreaErrorM2'])
        record(n+'-seam.json',d)
    for k in ['47','48']:
        r=ImagePlane(a[k])
        for n,s in enumerate(read('composition.json')[u] for u in ['main','inset']):
            c=ImagePlane(s['a'],s['k']);q=c.face.intersection(r.face)
            if not q.is_empty:print(k,n,np.round(r.uv(q.exterior.coords[:])*[2400,2811]).tolist()[:10])

    record('refined-seam.json',example(m['similarity']['anchors'],'similarity',True))
