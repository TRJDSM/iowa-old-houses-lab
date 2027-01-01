from look import *
mv=json.load(open('moved.json')); M={'171':mv['171shift'],'162':mv['162affine']}
def lay(n): return dict(M.get(n) or layer(key(n)),pb=False) if n in M else layer(key(n)) if key(n) in REV else dict(layer(key(n)),pb=False)
def grid(l,im,ll,sp,px):  # label candidate-scan uv along frame for picking lines
    c=merc(ll); k=1/math.cos(math.radians(ll[0])); mpp=sp*k/px; o=c-px*mpp/2; a,b,d=map(merc,l['a']); q=ImageDraw.Draw(im)
    for i in range(0,101,5):
        for s in (0,1):
            for j in range(0,101,1):
                u,v=(i/100,j/100) if s else (j/100,i/100); p=(a+u*(b-a)+v*(d-a)-o)/mpp
                if 0<=p[0]<px and 0<=p[1]<px: q.ellipse((p[0]-1,p[1]-1,p[0]+1,p[1]+1),fill='red'); (i==round(j/5)*5 or j%5==0) and q.text((p[0]+2,p[1]),f'{u*100:.0f},{v*100:.0f}',fill='blue',font_size=11)
    return im
def sbs(tag,c,nbs,uv,sp,px=760):
    l=lay(c); ll=uv2ll(l,uv); N=[lay(x) for x in nbs]; fetch(N+[l]); A=render(N,ll,sp,px); B=render([l],ll,sp,px); grid(l,A,ll,sp,px); grid(l,B,ll,sp,px); o=Image.new('RGB',(2*px+10,px)); o.paste(A,(0,0)); o.paste(B,(px+10,0)); o.save(f'out/s_{tag}.png')
if __name__=='__main__':
    sbs('171e','171',['172','173'],(.85,.5),370,1000)
    sbs('77w','77',['76','82'],(.06,.5),380,1000)
    sbs('58n','58b',['57a','57b','57c','59a'],(.5,.05),200)
    sbs('162n','162',['153','152'],(.6,.04),200)
