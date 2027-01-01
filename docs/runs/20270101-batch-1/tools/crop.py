"""crop.py tag span px n:u,v ...   left = approved only + others at original, right = trial"""
import sys
from look import *
MV=json.load(open('mv.json')); NEW=json.load(open('NEW.json')) if os.path.exists('NEW.json') else []
def L0(n): return dict(layer(key(n)),pb=False)
def L1(n): return dict(L0(n),a=MV[n]) if n in MV else L0(n)
def tile(ns,spots,span,px=620,cols=3):
    R=[x for x in R_() if name(x['key']) not in ns]; new=[L1(n) for n in ns]; old=[L0(n) for n in ns]; fetch(new); rows=[]
    for n,u,v in spots:
        c=uv2ll(L1(n),(u,v)); G=box(*(lambda m,r:(m[0]-r,m[1]-r,m[0]+r,m[1]+r))(merc(c),span)); nb=[x for x in R if g(x,False).intersects(G)]; fetch(nb)
        o=Image.new('RGB',(2*px+6,px+16),'white'); o.paste(render(nb+old,c,span,px),(0,16)); o.paste(render(nb+new,c,span,px),(px+6,16)); ImageDraw.Draw(o).text((3,1),f'{n} {u},{v}  L original  R trial',fill='blue',font_size=13); rows.append(o)
    return rows
def sheet(rows,cols,f):
    w,h=rows[0].size; W=Image.new('RGB',(w*cols+12*(cols-1),h*((len(rows)+cols-1)//cols)),'red')
    for i,r in enumerate(rows): W.paste(r,((i%cols)*(w+12),(i//cols)*h))
    W.save(f)
if __name__=='__main__':
    f,ns,span,*sp=sys.argv[1:]; sheet(tile(ns.split(','),[(a.split(':')[0],*map(float,a.split(':')[1].split(','))) for a in sp],float(span),480),2,f'out/{f}.png')
