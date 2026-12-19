from south import *
from compare import fit
plan=load('plan.json')
def obs(k,role):
    return [dict(group=int(i>=(4 if k=='47' else 3)),uv=uv(k,x,y),target=P[oid][v]) for i,(x,y,oid,v) in enumerate(plan[k][role])]
def error(b,o):return ft(viewer_web(b,o['uv']))-ft(web(o['target']))
def trial(k):
    rows=obs(k,'fit');run=fit(k)
    out={}
    for name in ['original','translation','rigid','similarity']:
        m=run(rows,name,False)
        m['folds']=[]
        for g in [0,1]:
            b=run([o for o in rows if o['group']!=g],name,False)['anchors']
            m['folds'].append(round(float(np.mean([np.linalg.norm(error(b,o)) for o in rows if o['group']==g])),2))
        m['fitEN']=np.array([error(m['anchors'],o) for o in rows]).round(2)
        out[name]=m
    return out
if __name__=='__main__':
    table={k:trial(k) for k in ['47','48']}
    record('trials.json',table)
    for k,models in table.items():print(k,[(n,m['folds']) for n,m in models.items()],models['original']['fitEN'].tolist())
