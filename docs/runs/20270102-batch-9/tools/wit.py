"""Old-map witnesses. Draw a piece of the 1891 or 1957 mosaic on the same ground frame as the 1901 sheets, and measure window by window how far one drawing must slide to land on another."""
import sys,urllib.parse
from cut import *
K=1/math.cos(math.radians(41.6))
T91=json.load(open(ROOT+'data/1891/tiles.json')); T57=json.load(open(ROOT+'data/1957/tiles.json'))
SRC={'1891':[T91]}; SRC.update({'1957_'+v:[t] for v,t in zip(('1','1a','2','3','4'),T57)})
ED={'1891':['1891'],'1957':[k for k in SRC if k[:4]=='1957']}
R0=6378137*math.pi; PID=f'.{os.getpid()}.part'
def tile_xy(m,z): n=2**z; return (m[0]+R0)/(2*R0)*n,(m[1]+R0)/(2*R0)*n
def getmos(ed,x0,y0,x1,y1,z=18):
    """mosaic on merc box (y down) -> image and its origin/mpp"""
    n=2**z; sz=2*R0/n; a0,b0=tile_xy((x0,y0),z); a1,b1=tile_xy((x1,y1),z); A0,B0,A1,B1=int(a0),int(b0),int(a1),int(b1); W=Image.new('RGBA',((A1-A0+1)*512,(B1-B0+1)*512),(0,0,0,0)); job=[]
    for s in ED[ed]:
        t=SRC[s][0]; w,so,e,no=t['bounds']; p,q=merc((no,w)),merc((so,e))
        for x in range(A0,A1+1):
            for y in range(B0,B1+1):
                X=-R0+x*sz; Y=-R0+y*sz
                if X+sz<p[0] or X>q[0] or Y+sz<p[1] or Y>q[1]: continue
                f=f'wt/{s}_{z}_{x}_{y}.png'; job.append((f,t['tiles'][0].replace('{z}',str(z)).replace('{x}',str(x)).replace('{y}',str(y)),x,y))
    todo=[j for j in job if not os.path.exists(j[0]) and not os.path.exists(j[0]+'.none')]
    for i in range(0,len(todo),5):
        ps=[(j,subprocess.Popen(['curl','-sS','-m','50','-w','%{http_code}','-o',j[0]+PID,j[1]],stdout=subprocess.PIPE,text=True)) for j in todo[i:i+5]]
        for j,p in ps:
            c=p.communicate()[0]
            if c=='200': os.rename(j[0]+PID,j[0])
            elif c in('404','204'): open(j[0]+'.none','w').close()
            else: print('tile failed',c,j[0])
    for f,_,x,y in job:
        if os.path.exists(f):
            t=Image.open(f).convert('RGBA').resize((512,512)); W.alpha_composite(t,((x-A0)*512,(y-B0)*512))
    return W,(-R0+A0*sz,-R0+B0*sz),sz/512
def old(ed,c,span,px):
    """same frame as render(): centre lat/lon, ground metres across"""
    k=1/math.cos(math.radians(c[0])); mpp=span*k/px; m=merc(c); o=m-px*mpp/2; W,O,s=getmos(ed,o[0],o[1],o[0]+px*mpp,o[1]+px*mpp)
    t=W.transform((px,px),Image.AFFINE,[mpp/s,0,(o[0]-O[0])/s,0,mpp/s,(o[1]-O[1])/s],Image.BICUBIC); b=Image.new('RGB',(px,px),'white'); b.paste(t,(0,0),t); b.info['al']=np.asarray(t)[:,:,3]>128; return b
if __name__=='__main__':
    # picture per sheet: 1901 at original | 1891 | 1957, over the same ground
    for n in sys.argv[1:]:
        l=dict(base(n),pb=False); l0=layer(key(n)); G=g(l0); x0,y0,x1,y1=G.bounds; c=((x0+x1)/2,(y0+y1)/2); ll=(math.degrees(2*math.atan(math.exp(-c[1]/6378137))-math.pi/2),math.degrees(c[0]/6378137)); sp=max(x1-x0,y1-y0)/K+60
        nb=[x for x in now() if g(x,False).intersects(box(c[0]-sp*K/2,c[1]-sp*K/2,c[0]+sp*K/2,c[1]+sp*K/2))]; fetch(nb+[l0]); px=800
        o=Image.new('RGB',(px*3+20,px),'red'); o.paste(render(nb+[l0],ll,sp,px,outline=[n]),(0,0)); o.paste(old('1891',ll,sp,px),(px+10,0)); o.paste(old('1957',ll,sp,px),(2*px+20,0)); ImageDraw.Draw(o).text((5,5),f'{n} + approved | 1891 | 1957   {round(sp)} m across',fill='blue',font_size=20); o.save(f'out/wit_{n}.png')
