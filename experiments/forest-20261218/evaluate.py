from compare import *
from score import stats
def run():
    verify()
    assert digest(here/'selection.json')=='006187b60ec0bf73fe3312c854cbece1ff0ee96868cc8deea53c813457f1850d'
    results={};review={}
    for n in (63,69):
        s=local('selection.json')[str(n)]
        train=local('training.json')[str(n)]
        check=local('checks.json')[str(n)]
        info={}
        for k,m in s['models'].items():
            ans=m['anchors']
            values=np.array([err(o,ans) for o in check])
            fresh=values[:5] if n==63 else values
            z=stats(fresh)
            info[k]=dict(newStats=z,checkEN=values,streetEN=[err(o,ans) for o in train])
            print(n,k,np.round([z['median'],z['p95'],z['worst'],z['rmse']],2))
            if k in ['original',s['challenger']]:print(values.round(1))
        selected=s['models'][s['challenger']]
        if s['gate']:review[n]=selected['anchors']
        probes=np.vstack((basis,[1,1],[o['uv'] for o in check]))
        def delta(M):
            return ft(viewer_web(M['anchors'],probes))-ft(viewer_web(selected['anchors'],probes))
        changes={g:delta(v) for g,v in selected['folds'].items()}
        changes['robust']=delta(model(n,train,s['challenger'],True))
        for i in range(len(train)):changes['drop'+str(i)]=delta(model(n,train[:i]+train[i+1:],s['challenger']))
        print('influence',[(g,round(float(np.linalg.norm(d,axis=1).max()),1)) for g,d in changes.items() if not g.startswith('drop')])
        results[n]=dict(results=info,probeUV=probes,deltaEN=changes)
    record('evaluation.json',results)
    record('trial.json',review)
if __name__=='__main__':run()
