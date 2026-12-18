from compare import *
m=read('models.json')
def xy(k,x,y,b=None):return ft(viewer_web(a[k] if b is None else b,uv(k,x,y)))
d={}
d['66 Indiana SW corrected vertex15']=delta(a['66'],dict(uv=uv('66',2233,801),target=P[1733221][15])).round(2)
d['66 street width ft']=round(float(np.linalg.norm(ft(web(P[1733221][16]))-ft(web(P[1733221][15])))),2)
for key,b in [('original',a['65c']),('translation',m['65c']['translation']['anchors'])]:
    d[key+' 65c minus 47 NW alley']=xy('65c',180,2654,b)-xy('47',588,237)
    d[key+' 65c minus 47 NE alley']=xy('65c',458,2654,b)-xy('47',862,237)
for x,y,i,v in [(755,2001,1729430,4),(755,2653,1729385,1)]:
    d['65a fixed at '+str(y)]=xy('65a',x,y)-ft(web(P[i][v]))
for k in ['67','65c']:
    for name,b in [('original',a[k]),('trial',m[k]['axis' if k=='67' else 'translation']['anchors'])]:
        B=ft(viewer_web(b,solve.basis))
        d[k+' '+name+' feet per pixel']=np.linalg.norm(B[1:]-B[0],axis=1)/([2400,2817] if k=='67' else [672,1041])
print({k:np.round(v,3).tolist() for k,v in d.items()})
save('neighbors.json',d)
