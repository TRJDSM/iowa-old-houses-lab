from wave import *
from types import FunctionType
import solve
assert hashlib.sha256((D/'plan.json').read_bytes()).hexdigest()=='74d684b0eb8209747d37e5935d952182c820dd8da08616b288c4779e5941f73c'
plan=read('plan.json')
def observations(k,role):
    return [dict(group=g,uv=uv(k,x,y),target=P[i][v]) for g,x,y,i,v in plan[k][role]]
def delta(b,o):
    return ft(viewer_web(b,o['uv']))-ft(web(o['target']))
def fit(k):
    B=viewer_web(a[k],solve.basis)
    h=B[1]-B[0];h=h/np.linalg.norm(h)
    return FunctionType(solve.fit.__code__,dict(vars(solve),a={73:a[k]},A=B,U=np.array([h,[-h[1],h[0]]]).T,web=web))
def select(k):
    func=fit(k);rows=observations(k,'fit');out={}
    for name in ['original','translation']+(['rigid','similarity','axis'] if k=='67' else []):
        m=func(rows,name,False)
        folds={}
        if k=='67':
            for g in sorted(set(o['group'] for o in rows)):
                z=func([o for o in rows if o['group']!=g],name,False)
                folds[g]=round(solve.rms([np.linalg.norm(delta(z['anchors'],o)) for o in rows if o['group']==g]),2)
        m['fitEN']=[delta(m['anchors'],o).round(2) for o in rows]
        m['heldStreetFeet']=folds
        out[name]=m
        print(k,name,folds,np.round(m.get('scale',[]),4),np.round(m['fitEN'],1).tolist())
    return out
if __name__=='__main__':save('models.json',{k:select(k) for k in ['67','65c']})
