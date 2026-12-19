from assess import *
from overlap import ImagePlane,partition
from geo import pix as oldpix
from pyproj.enums import TransformDirection
prior49=read('../../../data/controls/sheet49-translation-01.json')
j=read('joint.json')
orig=a['49']
s67=read('models.json')['67']['axis']['anchors']
def toanchors(w):
    lon,lat=WEB.transform(*w.T,direction=TransformDirection.INVERSE)
    return np.stack([lat,lon],1)
def screen():
    rows=[dict(uv=uv('49',x,y),target=P[i][v],group='N') for x,y,i,v in j['north']]
    rows.extend(dict(uv=o['uv'],target=pix(ll(o['lonLat'])),group='S') for o in prior49['observations'][6:])
    opts={'approved':orig,'priorTrial':read('joint-results.json')['49']['diagnosticOnly']}
    for name in ['rigid','similarity']:
        opts[name]=fit('49')(rows,name,False)['anchors']
    # Minimum squared drift at Laurel with north centroid translation fixed.
    B=viewer_web(orig,[[0,0],[1,0],[0,1]])
    X=viewer_web(orig,[o['uv'] for o in rows]);c=X[:2].mean(0);d=web(np.mean([o['target'] for o in rows[:2]],0))
    L,_,V=np.linalg.svd((X[2:]-c).T@(X[2:]-d))
    assert np.linalg.det(L@V)>0
    opts['pivot']=toanchors((B-c)@L@V+d)
    return opts
def score(b):
    def residual(x,y,t):return ft(viewer_web(b,uv('49',x,y)))-ft(t)
    def pair(k,bb,x,y,X,Y):return np.linalg.norm(residual(X,Y,viewer_web(bb,uv(k,x,y))))
    pairs=[pair('67',s67,*p) for p in j['pairs67to49'].values()]
    alley=[pair('66',a['66'],x,2735,X,252) for x,X in [(1623,138),(1908,425),(1940,459),(2232,748)]]
    old=[np.linalg.norm(ft(viewer_web(b,o['uv']))-ft(ll(o['lonLat']))) for o in prior49['observations']]
    other=[np.linalg.norm(residual(x,y,web(P[i][v]))) for x,y,i,v in j['other']]
    day=np.linalg.norm(residual(1466,833,web(P[1735678][2])))
    south=[np.linalg.norm(ft(viewer_web(b,o['uv']))-ft(viewer_web(o['neighborAnchors'],o['neighborUV']))) for o in prior49['seams'] if o['neighbor'].endswith('0041:')]
    return dict(anchors=b,ties67=np.round(pairs,1),alley66=np.round(alley,1),prior=np.round(old,1),east=np.round(other,1),dayWest=round(float(day),1),ties41=np.round(south,1))
if __name__=='__main__':
    d={}
    for n,b in screen().items():
        m=score(b);d[n]=m
        print(n,*[np.round(v,1).tolist() for v in [m['ties67'],m['alley66'],m['prior'],m['dayWest'],m['ties41']]])
    record('north.json',d)
    for k in ['47','48']:
        print(k,np.round([error(a[k],o) for o in obs(k,'checks')],1).tolist())
