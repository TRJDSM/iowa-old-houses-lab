"""duo.py tag px A:pos B:pos [C:pos] span A-uv : ink of A red, B blue, modern lines green, untrimmed paper."""
from cut import *; from fit import parcels,edges
tag,px,a,b,sp,uv=sys.argv[1:7]; px=int(px); sp=float(sp)
def P(t):
    n,o=t.split(':'); l=dict(base(n),k=[[.012,.014],[.985,.014],[.985,.98],[.012,.98]],pb=False); return dict(l,a=json.load(open(f'sv_{n}.json'))[int(o)]) if o!='now' else l
A,B=P(a),P(b); fetch([A,B]); c=uv2ll(A,[float(x)/100 for x in uv.split(',')]); ims=[np.asarray(render([L],c,sp,px).convert('L')).astype(int) for L in(A,B)]
o=np.full((px,px,3),255); da=np.clip((215-ims[0])*2,0,255); db=np.clip((215-ims[1])*2,0,255); o[...,1]-=np.clip(da+db,0,255)//1; o[...,2]-=da; o[...,0]-=db; I=Image.fromarray(np.clip(o,0,255).astype('uint8')); q=ImageDraw.Draw(I); m=merc(c); mpp=sp/math.cos(math.radians(c[0]))/px; org=m-px*mpp/2
for p in parcels([base(a.split(':')[0])],'t_'+a.split(':')[0]): q.line([tuple((np.array(x)-org)/mpp) for x in p.exterior.coords],fill=(0,170,0),width=1)
q.text((5,5),f'red {a}  blue {b}  green modern',fill='black',font_size=16); I.save(f'out/{tag}.png')
