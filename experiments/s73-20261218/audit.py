"""Exposed diagnostics only. No optimization. Distances in local ground feet."""
from challenge import place
from score import *
from measure import uv

def distance(a,b):
    return float(np.linalg.norm(ft(a)-ft(b)))

def run():
    out={}
    # Both ends on ink, except the upper-left corner of 63 under the large numeral.
    lengths={}
    for i,j in [(0,7),(1,2),(2,3),(2,5),(4,6),(5,7),(6,8),(8,9),(8,11),(9,12),(10,11),(11,12)]:
        x,y=[O['73-'+str(k)] for k in (i,j)]
        row={k:distance(viewer_web(ak,x['uv']),viewer_web(ak,y['uv'])) for k,ak in anc.items()}
        row['parcel']=distance(web(x['target']),web(y['target']))
        lengths[str(i)+'-'+str(j)]=row
    out['spans']=lengths
    out['barFeet']=distance(place(73,[234,2705]),place(73,[657,2705]))
    out['forest']={}
    for n,i,j,x,y in [(63,1722685,1718959,[2730,1460],[2728,1602]),(69,1722895,1722577,[163,1510],[163,1630])]:
        out['forest'][str(n)]=dict(ink=distance(place(n,x),place(n,y)),
            fabric=distance(web([1555,max(par[i][:,1])]),web([1555,min(par[j][:,1])])))
    # Washington east side, from N to S. Read the actual street-facing edges.
    target=[par[1745116][:,0].min(),par[1745116][:,1].min()]
    out['washingtonSE']={str(n):ft(place(n,p))-ft(web(target)) for n,p in
                         [(73,[2276,129]),(74,[182,237]),(80,[197,2752])]}
    out['washingtonNorth']={'exposed80':pix(ll(next(o['lonLat'] for o in rec[80]['observations'] if o['feature']=='13th / Washington NE'))),
        'edgeCandidate':par[1737275][np.argmax(par[1737275][:,1]-par[1737275][:,0])]}
    # Broad intersection windows, testing image texture only. Avoid claiming
    # centroids on roads hidden by trees. No shifts applied to any reference.
    photos=[np.asarray(Image.open(path(k)).convert('L'),float) for k in ['1930','1950','2023_2025_nc']]
    out['texture']={}
    for name,x,y in [('13 May',1573,368),('13 College',1574,650),('13 Clark',1575,1214),
                     ('14 Clark',1016,1213),('13 Forest',1576,1778)]:
        rows=[]
        for i,j in [(0,2),(1,2),(0,1)]:
            def norm(m):
                z=m-m.mean()
                return z/np.sqrt((z*z).sum())
            t=norm(photos[j][y-70:y+70,x-70:x+70])
            trials=[]
            for dx in range(-24,25,2):
                for dy in range(-24,25,2):
                    v=norm(photos[i][y+dy-70:y+dy+70,x+dx-70:x+dx+70])
                    trials.append((float((t*v).sum()),dx,dy))
            peak,dx,dy=max(trials)
            offset=ft(web([x+dx,y+dy]))-ft(web([x,y]))
            rows.append(dict(pair=[i,j],peak=peak,xy=[dx,dy],ENft=offset))
        out['texture'][name]=rows
        print(name,[(round(v['peak'],2),v['xy']) for v in rows])
    save('diagnostics.json',out)
    for k,v in lengths.items():print(k,[round(t,1) for t in v.values()])
    print(out['barFeet'],out['forest'],out['washingtonNorth'])
if __name__=='__main__':run()
