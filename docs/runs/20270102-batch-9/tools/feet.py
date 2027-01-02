"""Feet off at the same spots: original map versus now. A spot is one clear modern block edge on ground this sheet shows."""
import sys
from cut import *
import seg
from fit import parcels
N=json.load(open('N.json'))
def stats(n):
    l=N[n]; C=seg.good(seg.controls(dict(l),tag=n)); 
    if not C: return None
    b0=layer(key(n)) if True else None
    kb=key(n)[:-1] if n in('49w','38m','38w') else key(n); s=SH[kb]; o=dict(key=key(n),a=json.loads(json.dumps(BASE[kb]['a'])),r=s.get('r') or 'full',k=None,pb=False)
    if o['r']!='full' and l['r']=='full':
        m=reg(o['r']); o=dict(o,r='full',a=[uv2ll(o,((u-m[0])/m[2],(v-m[1])/m[3])) for u,v in((0,0),(1,0),(0,1))])
    now=[];was=[]
    for c in C:
        d=(merc(uv2ll(o,c['uv']))-merc(uv2ll(l,c['uv'])))/seg.K; now.append(abs(c['off'])); was.append(abs(c['off']+float(np.array(c['n'])@d)))
    f=lambda v:round(float(np.mean(v))*3.28084,1); return dict(spots=len(C),ftWas=f(was),ftNow=f(now),ftMedian=round(float(np.median(now))*3.28084,1),ftWorst=round(max(now)*3.28084,1),moved=round(float(np.median([np.hypot(*(merc(uv2ll(o,p))-merc(uv2ll(l,p))))/seg.K for p in l['k']]))*3.28084,1))
B=json.load(open(ROOT+'data/baseline-1901.json')); BASE={s['id']+':'+(s.get('part') or ''):s for s in B['sheets']}
def par(n):
    l=N[n]; f=f'parc_t_{n}.json'
    if not os.path.exists(f): parcels([dict(base(n))],'t_'+n)
for n in N: par(n)
out={n:stats(n) for n in N}; json.dump(out,open('feet.json','w'),indent=0)
for n,v in out.items(): print(n,v)
