"""Close before and after pairs: what is live now, and the new result."""
from cut import *
def zoom(f,T,px=480,cols=2):
    N=json.load(open('N.json')); A=now(); B=after(N); rows=[]
    for t,n,u,v,sp in T:
        c=uv2ll(base(n),(u/100,v/100)); m=merc(c); G=box(m[0]-sp,m[1]-sp,m[0]+sp,m[1]+sp); nb=[x for x in B if g(x,False).intersects(G)]; fetch(nb); o=Image.new('RGB',(2*px+6,px+18),'white'); o.paste(render([x for x in A if g(x,False).intersects(G)],c,sp,px),(0,18)); o.paste(render(nb,c,sp,px),(px+6,18)); ImageDraw.Draw(o).text((3,1),t+'   L live now   R new',fill='blue',font_size=14); rows.append(o)
    sheet(rows,cols,f)
if __name__=='__main__': zoom('out/zoom.png',PL.ZOOM)
