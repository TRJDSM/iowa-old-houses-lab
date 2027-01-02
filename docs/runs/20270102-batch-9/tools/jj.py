"""jj.py out span n:u,v ... : trial page drawn over neighbours (left: neighbours only, right: with trial page), same ground"""
from reg1 import *
sp=float(sys.argv[2]); R=[]
TP={k:json.load(open(f'r1_{k}.json'))['a'] for k in('14','10a','10b','4','32','31','155','25','23','93')}
def L(n): return dict(base(n),pb=False,a=TP[n],k=MK.get(n,[[.0,.0],[1,.0],[1,1],[0,1]]))
for s in sys.argv[3:]:
    n,uv=s.split(':'); u,v=map(float,uv.split(',')); b=L(n); c=uv2ll(b,(u/100,v/100)); m=merc(c); G=box(m[0]-sp*K/2,m[1]-sp*K/2,m[0]+sp*K/2,m[1]+sp*K/2)
    AP=[fixn(x) for x in now() if g(x,False).intersects(G)]; fetch(AP+[dict(b,k=None)]); o=Image.new('RGB',(1206,616),'white'); o.paste(render(AP,c,sp,600),(0,16)); o.paste(render([b],c,sp,600),(606,16)); ImageDraw.Draw(o).text((3,1),f'{n} {u},{v} neighbours | trial   '+' '.join(name(x['key']) for x in AP),fill='blue',font_size=13); R.append(o)
sheet(R,2,sys.argv[1])
