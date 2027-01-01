from rep import *
import shapely,pyproj
from shapely.geometry import shape
from PIL import ImageFilter
DJ=json.load(open('all.json')); BY={v['key']:n for n,v in DJ.items()}
def getL(n): return DJ[n] if n in DJ else layer(key(n))
U="https://services3.arcgis.com/kd9gaiUExYqUbnoq/ArcGIS/rest/services/Iowa_Parcels_2017/FeatureServer/0/query"
def parcels(ls,tag):
    f=f'parc_{tag}.json'
    if not os.path.exists(f):
        P=np.array([uv2ll(l,c) for l in ls for c in((0,0),(1,0),(0,1),(1,1))]); (a,b),(c,d)=P.min(0)-.0004,P.max(0)+.0004; F={};off=0
        while True:
            r=subprocess.run(['curl','-sS','-f','-m','60','-G',U]+sum([['--data-urlencode',x] for x in(f'geometry={b},{a},{d},{c}','geometryType=esriGeometryEnvelope','inSR=4326','spatialRel=esriSpatialRelIntersects','where=1=1','outSR=4326','outFields=OBJECTID','orderByFields=OBJECTID',f'resultOffset={off}','resultRecordCount=1000','f=geojson')],[]),capture_output=True,check=True)
            fs=json.loads(r.stdout)['features']; F.update({x['properties']['OBJECTID']:x for x in fs}); off+=len(fs)
            if len(fs)<1000: break
        json.dump(list(F.values()),open(f,'w'))
    P=[shapely.transform(shape(x['geometry']),lambda a:np.column_stack((a[:,0]*math.pi/180*6378137,-np.log(np.tan(math.pi/4+a[:,1]*math.pi/360))*6378137))).buffer(0) for x in json.load(open(f)) if x['geometry']]
    return [p for p in P if p.area*.56<6000]
def edges(P,k=1/math.cos(math.radians(41.6))):
    return unary_union([p.buffer(.4*k,join_style=2) for p in P]).buffer(-.4*k,join_style=2).boundary
DC={}
def dist(l):
    p=path(l)
    if p not in DC:
        im=img(l).convert('L'); bg=im.filter(ImageFilter.BoxBlur(20)); dk=Image.fromarray(((np.asarray(im).astype(int)<np.asarray(bg).astype(int)-45)*255).astype('uint8'))
        w=1200 if l['r']=='full' else 900; f=max(1,round(im.width/w)); dk=dk.filter(ImageFilter.MaxFilter(3)).resize((im.width//f,im.height//f),Image.NEAREST)
        D=np.full((dk.height,dk.width),40.); cur=dk
        for i in range(16):
            D[(np.asarray(cur)>0)&(D>i)]=i; cur=cur.filter(ImageFilter.MaxFilter(3))
        DC[p]=D
    return DC[p]
def measure(l,E,sub=(0,0,1,1),rng=14,step=.5):
    """Shift (E,N metres) that best lays parcel block edges on the sheet's dark lines."""
    D=dist(l); H,W=D.shape
    a,b,d=map(merc,l['a']); M=np.linalg.inv(np.array([b-a,d-a]).T); k=1/math.cos(math.radians(l['a'][0][0]))
    pts=[]; B=to_ground(l,uvpoly(dict(l,pb=False),False).intersection(box(*sub))).buffer(-4*k)
    e=E.intersection(B)
    for s in getattr(e,'geoms',[e]):
        if s.length>6*k: pts+= [s.interpolate(t).coords[0] for t in np.arange(0,s.length,1.2*k)]
    pts=np.array(pts)
    if len(pts)<60: return None
    mp=np.hypot(*(b-a))/W/k; best=[]
    def sc(dx,dy):
        q=(pts-np.array([dx*k,-dy*k])-a)@M.T*[W,H]; i=np.clip(q.round().astype(int),0,[W-1,H-1]); return np.minimum(D[i[:,1],i[:,0]]*mp,2.5).mean()
    R=np.arange(-rng,rng+.1,step); S=np.array([[sc(x,y) for x in R] for y in R]); j=np.unravel_index(S.argmin(),S.shape)
    o=S.copy(); yy,xx=np.ogrid[:len(R),:len(R)]; o[(yy-j[0])**2+(xx-j[1])**2<(3/step)**2]=9
    return dict(E=float(R[j[1]]),N=float(R[j[0]]),score=round(float(S.min()),2),now=round(float(sc(0,0)),2),rival=round(float(o.min()),2),n=len(pts))
Q={'all':(0,0,1,1),'NW':(0,0,.5,.5),'NE':(.5,0,1,.5),'SW':(0,.5,.5,1),'SE':(.5,.5,1,1)}
def report(n,E):
    l=getL(n); print(n,*[f"{q}:{'-' if not (m:=measure(l,E,s)) else 'E%+.1f N%+.1f (%.2f now %.2f rival %.2f)'%(m['E'],m['N'],m['score'],m['now'],m['rival'])}" for q,s in Q.items()],sep='\n   ')
if __name__=='__main__':
    for tag,ns in {'187':['187'],'A':['191','182','183','192','193','194','200'],'B':['228','229p1','229p2'],'C':['237a','237b','239'],'D':['208a','208b']}.items():
        fetch([getL(n) for n in ns]); E=edges(parcels([getL(n) for n in ns],tag))
        for n in ns: report(n,E)
