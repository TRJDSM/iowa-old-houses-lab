"""oshow.py file span px  sheet:u,v:opt,opt ...   one row per spot, one tile per option; neighbours as shown now."""
import sys,glob
from cut import *
W={}
for f in glob.glob('nb[0-9].json')+glob.glob('mine[0-9].json')+glob.glob('un[0-9].json')+glob.glob('v[0-9].json')+glob.glob('w[0-9].json')+glob.glob('x[0-9].json'): W.update(json.load(open(f)))
def opt(n,o): return layer(key(n))['a'] if o=='now' else W[n]['opts'][int(o)]['a']
if __name__=='__main__':
    f,span,px=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); rows=[]
    for s in sys.argv[4:]:
        n,uv,os_=s.split(':'); u,v=map(float,uv.split(',')); L0_=layer(key(n)); ol=os_.split(','); c=uv2ll(dict(L0_,a=opt(n,ol[-1] if ol[-1]!='now' else ol[0])),(u,v)); m=merc(c); G=box(m[0]-span,m[1]-span,m[0]+span,m[1]+span)
        nb=[x for x in now() if x['key']!=L0_['key'] and g(x,False).intersects(G)]; fetch(nb+[L0_]); row=Image.new('RGB',((px+5)*len(ol),px+16),'white')
        for i,o in enumerate(ol):
            l=dict(L0_,a=opt(n,o),pb=False); 
            if l['r']=='full' and L0_['key'] not in REV: l=dict(l,k=[[.012,.014],[.985,.014],[.985,.98],[.012,.98]])
            row.paste(render(nb+[l],c,span,px,outline=[n]),(i*(px+5),16)); ImageDraw.Draw(row).text((i*(px+5)+3,1),f'{n} @{u},{v} {o}',fill='blue',font_size=13)
        rows.append(row)
    w=max(r.width for r in rows); I=Image.new('RGB',(w,sum(r.height for r in rows)),'white'); y=0
    for r in rows: I.paste(r,(0,y)); y+=r.height
    I.save(f'out/{f}.png')
