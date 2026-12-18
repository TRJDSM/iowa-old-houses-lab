"""North-up working images at historical IIIF dimensions, resampled from inventory JP2."""
from geo import *
from numpy.lib.stride_tricks import sliding_window_view
def raster(n):
    im=scan(n,rec[n]['sourcePixels']).convert('L')
    if n==63:im=im.transpose(Image.Transpose.ROTATE_270)
    return np.asarray(im,dtype=float)
def uv(n,p):
    f=np.array(p)/rec[n]['sourcePixels'][::(-1 if n==63 else 1)]
    return np.stack([f[...,1],1-f[...,0]],axis=-1) if n==63 else f
def registration(n,m,points):
    r=cache['hit'](dict(type='https',url=rec[n]['source'],kind='jpg'),'jpg')
    assert r['sha256']==rec[n]['sha256']
    j=Image.open(r['path']).convert('L')
    assert list(j.size)==rec[n]['sourcePixels']
    if n==63:j=j.transpose(Image.Transpose.ROTATE_270)
    t=np.asarray(j,float)
    out=[]
    for x,y in points:
        z=t[y-30:y+30,x-30:x+30];z=z-z.mean()
        w=sliding_window_view(m[y-35:y+35,x-35:x+35],z.shape)
        w=w-w.mean(axis=(-1,-2),keepdims=True)
        r=(w*z).sum(axis=(-1,-2))/np.linalg.norm(z)/np.linalg.norm(w,axis=(-1,-2))
        dy,dx=np.array(np.unravel_index(r.argmax(),r.shape))-5
        out.append([x,y,int(dx),int(dy),round(float(r.max()),4)])
    return out
def pick(m,x,y,sx,sy):
    # sx points along horizontal border, sy along vertical, from junction
    out=[]
    for lo,hi in [(5,21),(22,39)]:
        xy=[]
        for z,i,j,s in [(m,x,y,sy),(m.T,y,x,sx)]:
            p=np.median(z[j+s*np.arange(lo,hi),i-6:i+7],axis=0)
            q=p.argmin()
            if q in (0,12) or np.median(p)-p[q]<24:raise ValueError((x,y,p))
            d=np.maximum(0,np.median(p)-p[q-1:q+2])
            xy.append(round(float(i+q-5.5+(d[2]-d[0])/d.sum()),2))
        out.append(xy)
    return out
def vertex(oid,x,y):
    p=par[oid]-[450,200]
    match=np.unique(p[np.linalg.norm(p-[x,y],axis=1)<1.1],axis=0)
    assert len(match)==1,(oid,match)
    return match[0]+[450,200]
def dataset():
    ms={n:raster(n) for n in [73,63,69]}
    qc={str(n):registration(n,ms[n],p) for n,p in [
      (73,[(64,515),(2160,421),(1522,1420),(817,2581),(2190,2470),(316,2700)]),
      (63,[(120,139),(2737,142),(1450,852),(92,1675),(2620,1430),(1700,2160)])]}
    print(qc)
    # seeds in image-edge coordinates. Measure two distinct strips per axis.
    obs={}
    for n,pts in [(73,[(2174,406,-1,1),(2180,1016,-1,-1),(2182,1127,-1,1),(860,1131,1,1),
          (864,1748,1,-1),(2186,1742,-1,-1),(865,1857,1,1),(2187,1852,-1,1),(869,2474,1,-1),(2188,2466,-1,-1),
          (817,2582,-1,1),(923,2582,1,1),(2188,2574,-1,1)]),
        (63,[(1349,137,-1,1),(1455,137,1,1),(2738,142,-1,1),(1347,742,-1,-1),(1452,743,1,-1),(2734,748,-1,-1),
          (1342,1458,-1,-1),(1450,1459,1,-1),(2730,1460,-1,-1)]),
        (69,[(165,189,1,1),(775,189,-1,1)])]:
        for i,b in enumerate(pts):
            o=rec[63 if i>=10 else n]['observations'][i-10 if i>=10 else i]
            try:
                if n==63 and i==2:
                    # Bold 3 covers junction. Trace uninterrupted limbs beyond numeral.
                    m=ms[n]
                    v=[[float(2731.5+np.median(m[t:t+18,2731:2744],axis=0).argmin()),
                        float(136.5+np.median(m[136:148,l:l+18],axis=1).argmin())]
                        for t,l in ((191,2640),(215,2658))]
                else:v=pick(ms[n],*b)
            except ValueError as e:raise RuntimeError((n,i)) from e
            target=pix(ll(o['lonLat']))
            assert min(np.linalg.norm(par[o['parcelOID']]-target,axis=1))<.02
            obs[f'{n}-{i}']=dict(n=n,feature=o['feature'],parcel=o['parcelOID'],strips=v,uv=uv(n,np.mean(v,axis=0)),target=target)
    print('points',len(obs))
    return ms,qc,obs

def freeze():
    m,q,obs=dataset()
    checks={}
    for group,oid,x,y,b in [
          ('B1W',1721556,280,313,(66,735,1,1)),('B1W',1737242,448,300,(501,697,1,-1)),
          ('B1W',1737169,617,301,(934,696,1,-1)),('B2',1731843,718,583,(1197,1420,1,-1)),
          ('B2',1731888,887,583,(1633,1418,-1,-1)),('B3E',1731791,930,866,(1744,2143,-1,-1)),
          ('B3E',1731541,972,866,(1853,2143,1,-1))]:
        v=pick(m[73],*b)
        checks['T'+str(len(checks)+1)]=dict(n=73,feature=group+' alley '+('south' if b[3]>0 else 'north')+' lip at lot line',group=group,
          parcel=oid,strips=v,uv=uv(73,np.mean(v,axis=0)),target=vertex(oid,x,y))
    for k,o in obs.items():
        i=int(k.split('-')[1])
        o['group']=(['May']+['College']*3+['Norton']*4+['Clark']*5)[i] if o['n']==73 else o['feature'].split('/ ')[-1].split()[0]
    exposed={o['parcelOID'] for o in obs.values() if 'parcelOID' in o}
    for n in (63,69,73,74,79,80):
        for e in (rec[n],rec[n].get('discardedScreen',{}).get('trial',{})):
            exposed.update(o['parcelOID'] for o in e.get('observations',[]))
    assert not exposed.intersection(o['parcel'] for o in checks.values())
    assert not set(o['group'] for o in obs.values()).intersection(o['group'] for o in checks.values())
    save('reserved.json',checks)
    save('open.json',dict(qc=q,observations=obs))
    save('freeze.json',dict(id='s73-20261218-A',base='014d8122680f61d6d505a367126dba33cd7f2e7a',
      keys=[rec[n]['key'] for n in (73,63,69,74,79,80)],
      files={p:digest(p) for p in ['sources.json','open.json','reserved.json','measure.py','../../data/controls/north-screen-01.json','../../data/baseline-1901.json']},
      frame='full JP2 resized to previous IIIF dimensions, UV original unrotated, target pixels in returned aerial extent. All feet local grid corrected for point scale.',
      identity='Street/property intersections by side from existing north record. New alley T junctions by counting W from 13th, variable frontage and measured breaks. Challenge adjacent lot ±50 ft. No roof or pipe assumed a monument.',
      lineage='All corners P2017, all ink LOC1901. Shared registration unknown with ISU imagery. Street, object and alley groups nested within common block fabric. No independent absolute datum test.',
      roles='Exposed 73-0..7 fit with leave-one-street-out selection, street total weight 1. Other open observations and all old seams exploratory only. Reserved T1..7 scored once after choice. New features, not new blocks or survey. Source images viewed separately before freeze. No holdout residual or overlay seen.',
      exclusions='No Clark, neighbors, rejected nearest picks, imagery or reserved alleys in training. Prior north holdouts exposed. 63-2 inferred under numeral.',
      uncertainty='Prior 1.5 m working correspondence tolerance (~5 ft); new lot points also test one-lot rivals. Paired strips sample ink, not independent repeats. Registration and continuity errors unknown.',
      models=['original','translation','rigid','similarity','axis'],
      rule='Equal street mean squared error on withheld streets. Prefer simpler model unless >2 ft CV RMSE reduction and no street worsens by >5 ft in RMSE. Test independent axis scales only if unequal printed and parcel proportions support them and overdetermined folds. Reject implausible geometry. No shear. Freeze one challenger before final. Compare original, translation and chosen on all reserved groups, test regressions and joins. Defer release without independent geographic support or with unresolved reliable conflicts.'))
    (D/'freeze.sha256').write_text(digest('freeze.json')+'  freeze.json\n')
    print(digest('freeze.json'))
if __name__=='__main__':freeze()
