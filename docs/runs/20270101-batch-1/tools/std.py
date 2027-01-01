"""Sanborn drew at 50 ft to the inch. Rebuild each sheet at that one scale (no stretch, no skew), then only slide and turn it onto the block edges."""
import sys
from scan import *
MPP=.1403
def std(l,turn=0.,mpp=MPP):
    r=reg(l['r']); im=img(l); W=2400*r[2]; H=im.height/im.width*W; A,b,d=map(merc,l['a']); c=A+(b-A)/2+(d-A)/2
    u=(b-A)/np.hypot(*(b-A)); v=(d-A)/np.hypot(*(d-A)); w=u+np.array([v[1],-v[0]]); t=math.atan2(w[1],w[0])+turn; u=np.array([math.cos(t),math.sin(t)]); v=np.array([-u[1],u[0]]); U=u*W*mpp*K; V=v*H*mpp*K; o=c-U/2-V/2
    f=lambda x:[round(math.degrees(2*math.atan(math.exp(-x[1]/6378137))-math.pi/2),7),round(math.degrees(x[0]/6378137),7)]
    return dict(l,a=[f(o),f(o+U),f(o+V)])
def fitstd(n,l=None,start=None):
    l=l or layer(key(n)); fetch([l]); s=start or std(l); best=None
    for rng in(7,7,7,7):
        G=good(controls(s,tag=n))
        if len(G)<6: break
        q=st(G); q.update(a=s['a'],loo=round(loo(G,'rigid'),2) if len(G)>=9 else None,rms=round(float(np.sqrt(np.mean([c['off']**2 for c in G]))),2))
        sc=(q['in2']*q['n'],-q['mean'])
        if best is None or sc>best[0]: best=(sc,q)
        f,H=robust(G,'rigid'); s=std(move(s,f))
    return best and best[1]
if __name__=='__main__':
    i,k=int(sys.argv[1]),int(sys.argv[2]); L=sys.argv[3:]; out={}
    if not L: L=[name(e['key']) for e in json.load(open(ROOT+'data/placement-tracker.json'))['entries'] if e['status'] in('deferred','rejected') and os.path.exists(f"parc_t_{name(e['key'])}.json")]
    for n in L[i::k]:
        try: out[n]=fitstd(n)
        except Exception as ex: out[n]=dict(err=repr(ex)[:100])
    json.dump(out,open(f'std{i}.json','w'))
