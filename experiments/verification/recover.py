"""Consume anonymous fit/selection arrays in feet. No case labels, seed or test points."""
import json
import sys
import numpy as np

MODELS = ['keep','translation','rigid','similarity','affine']
IDENTITY = np.eye(3,2)

def fit(x,y,kind,robust=True):
    if kind=='keep':
        return IDENTITY
    weights=np.ones(len(x))
    for _ in range(10 if robust else 1):
        w=weights/weights.sum()
        a,b=w@x,w@y
        u,v=x-a,y-b
        if kind=='translation':
            m=np.eye(2)
        elif kind=='affine':
            r=np.sqrt(w[:,None])
            m=np.linalg.lstsq(r*u,r*v,rcond=None)[0]
        else:
            left,_,right=np.linalg.svd((u*w[:,None]).T@v)
            m=left@np.diag([1,np.sign(np.linalg.det(left@right))])@right
            if kind=='similarity':
                m*=np.sum(w[:,None]*(u@m)*v)/np.sum(w[:,None]*u*u)
        shift=b-a@m
        residual=np.linalg.norm(x@m+shift-y,axis=1)
        weights=np.minimum(1,7/np.maximum(residual,1e-9))
    return np.vstack([m,shift])

def predict(obs):
    xy=np.array(obs['fit'])
    x,y=xy[:,:2],xy[:,2:]
    test=np.array(obs['select'])
    p=np.column_stack([test[:,:2],np.ones(len(test))])
    matrices={k:fit(x,y,k) for k in MODELS}
    matrices['ordinary_affine']=fit(x,y,'affine',False)
    distances={k:np.linalg.norm(p@m-test[:,2:],axis=1) for k,m in matrices.items()}
    scores={k:float(np.median(d)) for k,d in distances.items()}
    chosen='keep'
    for k in MODELS[1:]:
        if scores[k]+max(1,.12*scores[chosen])<scores[chosen]:
            chosen=k
    sv=np.linalg.svd(x-x.mean(0),compute_uv=False)/np.sqrt(len(x))
    decision=chosen
    if len(x)<8 or len(p)<6 or min(sv)<140 or np.max(abs(x.mean(0)))>170:
        decision='defer_support'
    elif scores[chosen]>8 or np.percentile(distances[chosen],90)>15:
        decision='defer_residuals'
    elif chosen!='keep' and np.mean(distances[chosen]<distances['keep'])<.7:
        decision='defer_unstable'
    return dict(models={k:m.tolist() for k,m in matrices.items()},
                decision=decision,selection_median=scores)

if __name__=='__main__':
    json.dump([predict(obs) for obs in json.load(sys.stdin)],sys.stdout,allow_nan=False)
