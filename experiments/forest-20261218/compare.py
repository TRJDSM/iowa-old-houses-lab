from common import *
from types import FunctionType
import solve

def model(n,items,name,robust=False):
    # Reuse the frozen numerical solver with isolated copies of sheet-dependent globals.
    B=viewer_web(a[n],basis)
    h=B[1]-B[0];h=h/np.linalg.norm(h)
    R=np.array([h,[-h[1],h[0]]]).T
    fun=FunctionType(solve.fit.__code__,dict(vars(solve),a={73:a[n]},A=B,U=R))
    return fun(items,name,robust)
def verify():
    assert digest(here/'design.json')==local('lock.json')['design']
    for f,h in local('design.json')['hashes'].items():assert digest(here/f)==h
def choose():
    verify()
    result={}
    for n in (63,69):
        items=local('training.json')[str(n)]
        models={}
        for name in ('original','translation','rigid','similarity','axis'):
            full=model(n,items,name)
            folds={}
            for group in sorted(set(t['group'] for t in items)):
                fit=model(n,[t for t in items if t['group']!=group],name)
                e=[np.linalg.norm(err(o,fit['anchors'])) for o in items if o['group']==group]
                folds[group]=dict(rms=rms(e),**fit)
            full.update(folds=folds,cv=rms([t['rms'] for t in folds.values()]))
            models[name]=full
            print(n,name,round(full['cv'],2),np.round([t['rms'] for t in folds.values()],2),np.round(full.get('scale',[]),5))
        def wins(m,b):
            M,B=models[m],models[b]
            return M['cv']+2<=B['cv'] and all(v['rms']<=B['folds'][k]['rms']+5 for k,v in M['folds'].items())
        chosen='translation'
        for k in ['rigid','similarity','axis']:
            if wins(k,chosen):chosen=k
        result[n]=dict(models=models,challenger=chosen,gate=wins(chosen,'original'),before=a[n])
        print(n,chosen,result[n]['gate'])
    record('selection.json',result)
    print(digest(here/'selection.json'))
if __name__=='__main__':choose()
