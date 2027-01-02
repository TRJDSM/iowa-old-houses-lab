from strip import *
_sv={}
def L_(n,i):
    b=dict(layer(key(n)),pb=False,k=None) if i=='now' else None
    if i=='now':
        from cut import base as bb; return dict(bb(n),pb=False,k=None)
    return dict(layer(key(n)),pb=False,k=None,r='full',a=json.load(open(f'sv_{n}.json'))[int(i)])
def pt(t,q): n,i=t.split(':'); return merc(uv2ll(L_(n,i),(q[0]/100,q[1]/100)))
def cmp_(A,B,P):
    """feet from A's copy of each corner to B's copy, along E and N"""
    o={k:(pt(B,b)-pt(A,a))*[1,-1]*3.28/K for k,(a,b) in P.items()}; print(A,'->',B,{k:(round(float(v[0])),round(float(v[1]))) for k,v in o.items()})
