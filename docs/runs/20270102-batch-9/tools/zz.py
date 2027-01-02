"""zz.py out span n:u,v ...  close-ups of the new result only"""
from cut import *
N=json.load(open('N.json')); B=after(N); f,sp,*T=sys.argv[1:]; sp=float(sp); R=[]
for t in T:
    n,q=t.split(':'); u,v=map(float,q.split(',')); c=uv2ll(base(n),(u/100,v/100)); m=merc(c); r=sp*1.34; G=box(m[0]-r,m[1]-r,m[0]+r,m[1]+r); b=[x for x in B if g(x,False).intersects(G)]; fetch(b)
    o=Image.new('RGB',(640,658),'white'); o.paste(render(b,c,sp,640),(0,18)); ImageDraw.Draw(o).text((3,1),t,fill='blue',font_size=14); R.append(o)
sheet(R,3,f'out/zz_{f}.png')
