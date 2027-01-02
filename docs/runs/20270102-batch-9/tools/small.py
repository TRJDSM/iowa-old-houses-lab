from cut import *
N=json.load(open('N.json'))
for n in N:
    if n in PL.MOVED: continue
    try: a=g(cur(n)); b=g(N[n],False); print(n,name(cur(n)['key']),'lost %.0f gained %.0f m2'%(a.difference(b).area*.56,b.difference(a).area*.56),'widest lost %.1f m'%max([0]+[2*q.area/q.length*.7477*2 for q in getattr(a.difference(b),'geoms',[a.difference(b)]) if q.area>2]))
    except Exception as e: print(n,e)
