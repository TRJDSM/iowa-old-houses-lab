"""tv.py out n ... : page at its trial position with approved pages | 1891 | 1957, same frame; page outlined"""
from reg1 import *
def tv(n,a=None,span=None,px=800,c=None):
    a=a or json.load(open(f'r1_{n}.json'))['a']; b=dict(base(n),pb=False,a=a,k=MK.get(n,[[.03,.03],[.97,.03],[.97,.965],[.03,.965]])); G=g(b,False); x0,y0,x1,y1=G.bounds
    c=c or uv2ll(b,(sum(p[0] for p in b['k'])/4,.5)); sp=span or max(x1-x0,y1-y0)/K*1.02
    AP=[fixn(x) for x in now() if name(x['key'])!=n and g(x,False).intersects(Point(merc(c)).buffer(sp*K))]; fetch(AP+[dict(b,k=None)])
    o=Image.new('RGB',(px*3+20,px+18),'red'); o.paste(render(AP+[b],c,sp,px,outline=[n]),(0,18))
    o.paste(old('1891',c,sp,px),(px+10,18)); o.paste(old('1957',c,sp,px),(2*px+20,18)); ImageDraw.Draw(o).text((3,1),f'{n} trial {sp:.0f} m',fill='white',font_size=14); return o
if __name__=='__main__': sheet([tv(n) for n in sys.argv[2:]],1,sys.argv[1])
