"""Selection uses open street groups only. No adjustment for any other sheet."""
from geo import *
from pyproj.enums import TransformDirection
frozen='40d1b642a62aa102d65f0f6bcf8c8e2da4913941c6121dab2334962b0b61e999'
assert digest('freeze.json')==frozen
plan=read('freeze.json')
for p,h in plan['files'].items():assert digest(p)==h
O=read('open.json')['observations']
training=[O['73-'+str(i)] for i in range(8)]
scale=Proj(26915).get_factors(-93.636,41.606).meridional_scale
def ft(w):return grid_xy(w)/(.3048*scale)
basis=np.array([[0,0],[1,0],[0,1]])
A=viewer_web(a[73],basis)
axis=A[1]-A[0];axis=axis/np.linalg.norm(axis)
U=np.array([axis,[-axis[1],axis[0]]]).T
def fit(obs,model,robust=False):
    if model=='original':return dict(anchors=a[73])
    X=viewer_web(a[73],[o['uv'] for o in obs])
    Y=web(np.array([o['target'] for o in obs]))
    groups=[o['group'] for o in obs]
    base=np.array([1/groups.count(g) for g in groups])
    w=base.copy()
    for _ in range(8 if robust else 1):
        c=np.average(X,axis=0,weights=w);d=np.average(Y,axis=0,weights=w)
        x=(X-c)@U;y=(Y-d)@U
        s=np.ones(2)
        R=np.eye(2)
        for j in range(32):
            if model=='translation':break
            l,sv,r=np.linalg.svd(((x*s).T*w)@y)
            R=l@r
            if np.linalg.det(R)<0:
                l[:,-1]*=-1
                R=l@r
            num=np.sum(w[:,None]*x*(y@R.T),0);den=np.sum(w[:,None]*x*x,0)
            if model=='similarity':s[:]=num.sum()/den.sum()
            if model=='axis':
                assert len(obs)>=4 and np.linalg.matrix_rank(x)==2
                s=num/den
        M=U@np.diag(s)@R@U.T
        assert np.linalg.det(M)>0 and min(s)>.90 and max(s)<1.10
        pred=(X-c)@M+d
        w=base/np.maximum(1,np.linalg.norm(ft(pred)-ft(Y),axis=1)/5)
    B=(A-c)@M+d
    lon,lat=WEB.transform(*B.T,direction=TransformDirection.INVERSE)
    ans=np.stack([lat,lon],1)
    assert np.max(np.abs(viewer_web(ans,basis)-B))<1e-6
    return dict(anchors=ans,scale=s,ccw=np.degrees(np.arctan2(R[0,1],R[0,0])),
                stretchRank=np.linalg.svd(x*np.sqrt(base[:,None]),compute_uv=False))
def err(o,anc):
    return ft(viewer_web(anc,o['uv']))-ft(web(o['target']))
def rms(x):return float(np.sqrt(np.mean(np.square(x))))
def run():
    models=plan['models']
    table={}
    for name in models:
        full=fit(training,name)
        folds={}
        for g in ['May','College','Norton']:
            sub=fit([o for o in training if o['group']!=g],name)
            folds[g]=dict(rmse=rms([np.linalg.norm(err(o,sub['anchors'])) for o in training if o['group']==g]),**sub)
        full.update(folds=folds,cv=rms([s['rmse'] for s in folds.values()]))
        table[name]=full
        print(name,round(full['cv'],2),[round(s['rmse'],2) for s in folds.values()],np.round(full.get('scale',[]),5),round(full.get('ccw',0),3))
    chosen='original'
    for name in models[1:]:
        best,new=table[chosen],table[name]
        if new['cv']+2<best['cv'] and all(r['rmse']<=best['folds'][g]['rmse']+5 for g,r in new['folds'].items()):
            chosen=name
    print(chosen)
    save('choice.json',dict(freeze=frozen,script=digest('solve.py'),pointScale=scale,models=table,chosen=chosen,
         key=rec[73]['key'],anchorBefore=a[73],experimentalOnly=table[chosen]['anchors']))
    print(digest('choice.json'))
if __name__=='__main__':run()
