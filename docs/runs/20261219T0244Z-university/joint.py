from compare import *
from pyproj.enums import TransformDirection
j=read('joint.json')
a['65a']=next(e['originalAnchors'] for e in read('../../../data/placement-tracker.json')['entries'] if e['key'].endswith('0065:a'))
a['67']=read('models.json')['67']['axis']['anchors']
a['65c']=read('models.json')['65c']['translation']['anchors']
def at(k,x,y,b=None):return viewer_web(a[k] if b is None else b,uv(k,x,y))
def anchors(w):
    x,y=WEB.transform(*w.T,direction=TransformDirection.INVERSE)
    return np.stack([y,x],1)
def target(r):return web(P[r[2]][r[3]])
def err(k,r,b):return ft(at(k,*r[:2],b))-ft(target(r))
shift=np.mean([target(r)-at('49',*r[:2]) for r in j['north']],0)
b49=anchors(viewer_web(a['49'],solve.basis)+shift)
def check49(b):
    prior=read('../../../data/controls/sheet49-translation-01.json')['observations']
    return dict(northEN=[err('49',r,b).round(1) for r in j['north']+j['other']],
     residual49minus67={key:(ft(at('49',X,Y,b))-ft(at('67',x,y))).round(1) for key,(x,y,X,Y) in j['pairs67to49'].items()},
     priorDistances=[round(float(np.linalg.norm(ft(viewer_web(b,r['uv']))-ft(ll(r['lonLat'])))),1) for r in prior])
rows=j['fit'];X=np.array([r[:2] for r in rows]);Y=np.array([target(r) for r in rows])
w=np.array([1/4]*8+[1/3]*3)
p=np.average(X,0,w);q=np.average(Y,0,w)
x=X-p;y=Y-q
l,s,v=np.linalg.svd((x.T*w)@y)
R=l@v
assert np.linalg.det(R)<0
M=R*s.sum()/np.sum(w[:,None]*x*x)
def joint(x,y):return (np.array([x,y])-p)@M+q
def cut(x,y,X,Y):return anchors(np.array([joint(x,y),joint(X,y),joint(x,Y)]))
ba=cut(672,0,2400,2817);bc=cut(0,2817*.63,672,2817)
def check65(merged):
    def loc(x,y):return ft(joint(x,y) if merged else at('65c' if x<672 else '65a',x,y))
    return {z:[(loc(*r[:2])-ft(target(r))).round(2) for r in j[z]] for z in ['fit','check']}|dict(minus47=[(loc(x,y)-ft(at('47',X,Y))).round(2) for x,y,X,Y in j['47pairs']])
out={'49':dict(approved=a['49'],diagnosticOnly=b49,original=check49(a['49']),test=check49(b49)),
'65':dict(a=ba,c=bc,previous=check65(False),unified=check65(True))}
if __name__=='__main__':
    save('joint-results.json',out)
    for k in ['original','test']:print(k,json.dumps(out['49'][k],default=lambda x:x.tolist()))
    for k in ['previous','unified']:
        for z,v in out['65'][k].items():
            print(k,z,np.round(np.linalg.norm(v,axis=1),1).tolist())
