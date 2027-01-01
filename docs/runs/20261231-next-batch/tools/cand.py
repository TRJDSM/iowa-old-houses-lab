from seg import *
def move(l,f):
    p=-f.p*K; out=[]
    for u,v in((0,0),(1,0),(0,1)):
        a,b,d=map(merc,l['a']); x=a+u*(b-a)+v*(d-a); q=np.array([u-.5,v-.5])
        if len(p)==2: D=p
        elif len(p)==3: D=p[:2]+p[2]*np.array([q[1]*1.18,-q[0]])
        else: D=np.array([p[0]+p[2]*q[0]+p[3]*q[1],p[1]+p[4]*q[0]+p[5]*q[1]])
        x=x+D; out.append([round(math.degrees(2*math.atan(math.exp(-x[1]/6378137))-math.pi/2),7),round(math.degrees(x[0]/6378137),7)])
    return dict(l,a=out)
out={}
for n,m in(('171','shift'),('171','rigid'),('162','affine'),('162','rigid')):
    l=layer(key(n)); G=good(controls(l)); f=solve(G,m); G2=[c for c in G if abs(c['off']-f(c))<2]; f=solve(G2,m); print(n,m,'kept',len(G2),'of',len(G),f.p.round(2))
    l2=move(l,f); H=good(controls(l2,tag=n)); print('  re-measured',len(H),'rmse',round(float(np.sqrt(np.mean([c['off']**2 for c in H]))),2),'max',max(abs(c['off']) for c in H)); out[n+m]=l2
json.dump(out,open('moved.json','w'))
# neighbours: how far the approved sheets themselves sit from the same lots
for n in '153 172 165 176 173 161 163 49 27 21 24 28 203'.split():
    try:
        l=layer(key(n)); fetch([l])
    except KeyError: continue
