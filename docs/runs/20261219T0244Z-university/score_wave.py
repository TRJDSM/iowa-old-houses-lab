from compare import *
models=read('models.json')
def xy(k,x,y,b=None):return ft(viewer_web(a[k] if b is None else b,uv(k,x,y)))
def seams(k,b):
    z={}
    if k in ['66','67']:
        for o in read('../../../data/controls/sheet49-translation-01.json')['seams']:
            if o['neighbor'].endswith(k+':'):
                z[o['feature']+' to49 E only']=round(float((ft(viewer_web(b,o['neighborUV']))-ft(viewer_web(a['49'],o['uv'])))[0]),2)
    if k=='67':
        for i,j in [(687,692),(798,801),(1565,1566),(1675,1677)]:
            z['8th '+str(i)+' minus 66']=xy(k,146,i,b)-xy('66',2234,j)
    if k=='65c':
        for y in [2000,2263,2654]:z['minus 65a '+str(y)]=xy(k,672,y,b)-xy('65a',672,y)
    if k=='64n':
        for x in [722,1554,2287,2730]:z['minus 64s '+str(x)]=xy(k,x,828,b)-xy('64s',x,828)
    return {u:np.round(v,2) for u,v in z.items()}
def score(k,b):
    q=np.array([delta(b,o) for o in observations(k,'check')])
    d=np.linalg.norm(q,axis=1)
    return dict(checkEN=q.round(2),dist=d.round(2),medianP90Max=np.percentile(d,[50,90,100]).round(2),seams=seams(k,b))
out={}
for k,name in [('67','axis'),('65c','translation'),('64n',None),('66',None)]:
    out[k]=dict(original=score(k,a[k]))
    if name:out[k][name]=score(k,models[k][name]['anchors'])
    for m,s in out[k].items():print(k,m,s['checkEN'].tolist(),s['medianP90Max'],{n:np.array(v).tolist() for n,v in s['seams'].items()})
prior=next(e['observations'] for e in read('../../../data/controls/north-screen-01.json')['entries'] if e['key'].endswith('66:'))
out['66']['prior']={o['feature']:(ft(viewer_web(a['66'],o['uv']))-ft(ll(o['lonLat']))).round(2) for o in prior}
print('66 prior',np.round(list(out['66']['prior'].values()),1).tolist())
save('scores.json',out)
