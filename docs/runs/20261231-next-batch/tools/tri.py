import sys,time
from fit import *
t=json.load(open(ROOT+'data/placement-tracker.json'))['entries']
c=[e for e in t if e['status'] in('deferred','rejected') and e['sheet'] not in(218,232,233,234,235,236,237,238,65,217,221,222,87,88,89)]
RG=[g(x,False) for x in R_()]
L=[name(e['key']) for e in c]; i,n=map(int,sys.argv[1:]); out={}
for nm in L[i::n]:
    l=layer(key(nm)); 
    try:
        fetch([l]); E=edges(parcels([l],'t_'+nm)); P=g(l,False); tch=sum(P.buffer(25).intersects(q) for q in RG)
        cov=unary_union([q for q in RG if q.intersects(P)]).intersection(P).area/P.area
        m={q:measure(l,E,s,rng=12,step=1) for q,s in Q.items()}; out[nm]=dict(m=m,touch=tch,cov=round(cov,2),area=round(P.area*.56))
    except Exception as ex: out[nm]=dict(err=repr(ex)[:150])
    json.dump(out,open(f'tri{i}.json','w'))
