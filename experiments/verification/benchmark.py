"""Separate generator/scorer and blind recovery child. All coordinates in local ground feet."""
from pathlib import Path
import hashlib,json,sys,subprocess,tempfile,secrets,csv
import numpy as np

here=Path(__file__).resolve().parent
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
seed=int(sys.argv[2]) if len(sys.argv)>2 else secrets.randbits(64)
rng=np.random.Generator(np.random.PCG64(seed))
def digest(b):return hashlib.sha256(b).hexdigest()
def encode(o):return json.dumps(o,separators=(',',':'),sort_keys=True).encode()
families=['unchanged','translation','rotation','scale','combined','affine','bad_matches',
          'cluster','sparse','local_bow','shared_bias','noisy_unchanged','unseen_edge']
def generate(k):
    signs=rng.choice([-1,1],size=6)
    t=signs[:2]*rng.uniform([16,9],[36,23])
    angle=signs[2]*rng.uniform(.02,.048)
    scale=1+signs[3]*rng.uniform(.022,.045)
    c,s=np.cos(angle),np.sin(angle)
    rot=np.array([[c,s],[-s,c]])
    a=np.eye(2)
    b=np.zeros(2)
    if k=='rotation':a=rot
    if k=='scale':a=a*scale
    if k=='translation':b=t
    if k in ('combined','bad_matches','cluster','sparse','local_bow','unseen_edge'):
        a,b=rot*scale,t
    if k=='affine':
        a,b=rot@np.array([[1.04,.035],[-.01,.96]]),t
    def truth(x):
        y=x@a+b
        if k=='local_bow':
            y[:,0]+=signs[4]*38*(x[:,1]/600)**2
        if k=='unseen_edge':
            y[:,1]+=signs[5]*48*np.maximum(0,(x[:,0]-310)/170)**2
        return y
    def observe(n):
        x=rng.uniform([-480,-600],[480,600],(n,2))
        if k=='cluster': x=x*.22+[-300,330]
        if k=='unseen_edge':x[:,0]=x[:,0]*.8-96
        # Each array has separate picks. Adjacent rows share an observation bias.
        error=rng.normal(0,2,(n//2,2)).repeat(2,axis=0)
        error+=rng.normal(0,7 if k=='noisy_unchanged' else 3,(n,2))
        if k=='shared_bias':error+=t
        if k=='bad_matches':error[::5,0]+=signs[4]*45
        return np.column_stack([x,truth(x)+error]).tolist()
    obs=dict(fit=observe(4 if k=='sparse' else 20),select=observe(4 if k=='sparse' else 12))
    return obs,truth

batch=[(k,*generate(k)) for k in families for _ in range(24)]
rng.shuffle(batch)
inputs=encode([obs for k,obs,f in batch])
code={path.name:digest(path.read_bytes()) for path in [here/'recover.py',Path(__file__)]}
manifest=dict(version=1,scripts=code,inputs=digest(inputs),seed_commitment=digest(str(seed).encode()),
              numpy=np.__version__,python=sys.version.split()[0],blind_cases=len(batch))
def save(name,data):
    with (out/name).open('xb') as f:f.write(data)
save('freeze.json',encode(manifest))
with tempfile.TemporaryDirectory() as tmp:
    raw=subprocess.run([sys.executable,'-I','-B',str(here/'recover.py')],input=inputs,
                       cwd=tmp,stdout=subprocess.PIPE,check=True).stdout
pred=json.loads(raw)
assert len(pred)==len(batch)
frozen=encode(pred)
save('predictions.json',frozen)
save('predictions.sha256',(digest(frozen)+'\n').encode())
assert digest((out/'predictions.json').read_bytes())==digest(frozen)
# Only after freezing, construct the independent scoring grid and reveal cases.
grid=np.array([(x,y) for x in np.linspace(-480,480,17) for y in np.linspace(-600,600,15)])
edge=(abs(grid[:,0])==480)|(abs(grid[:,1])==600)
q=np.column_stack([grid,np.ones(len(grid))])
errors={};cases=[]
for i,((k,obs,truth),p) in enumerate(zip(batch,pred)):
    target=truth(grid)
    decision=p['decision']
    selected='keep' if decision.startswith('defer') else decision
    e={m:q@matrix-target for m,matrix in p['models'].items()}
    e['policy']=e[selected]
    cases.append(dict(id=i,family=k,decision=decision))
    for m,v in e.items():
        for group in (k,'all'):errors.setdefault((group,m),[]).append(v)
def metrics(v):
    d=np.linalg.norm(v,axis=2)
    return [round(float(num),3) for num in (np.median(d),np.percentile(d,95),d.max(),
            *v.mean((0,1)),np.percentile(d[:,edge],95),np.percentile(d[:,~edge],95))]
with (out/'metrics.csv').open('x') as f:
    w=csv.writer(f);w.writerow('family model median p95 worst biasE biasN boundary95 interior95'.split())
    for (k,m),v in sorted(errors.items()):w.writerow([k,m,*metrics(np.array(v))])
save('reveal.json',encode(dict(seed=seed,cases=cases)))
print('Frozen',len(batch),'predictions',digest(frozen),'seed',seed)
