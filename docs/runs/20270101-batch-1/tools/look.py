import sys
from rep import *
mv=json.load(open('moved.json')) if os.path.exists('moved.json') else {}
def see(tag,ns,out=1300,extra=(),only=None,c=None,span=None,lay=None):
    L=[(lay or {}).get(n) or mv.get(n) or layer(key(re.sub('(affine|rigid|shift)$','',n)),pb=False) for n in ns]; G=unary_union([g(l,False) for l in L]); x0,y0,x1,y1=G.bounds
    cc=((x0+x1)/2,(y0+y1)/2); ll=c or (math.degrees(2*math.atan(math.exp(-cc[1]/6378137))-math.pi/2),math.degrees(cc[0]/6378137)); sp=span or max(x1-x0,y1-y0)*.7477+50
    ids={l['key'] for l in L}; nb=[x for x in R_() if x['key'] not in ids]; fetch(L+[x for x in nb if g(x,False).intersects(G.buffer(40))])
    nb=[x for x in nb if os.path.exists(path(x))]
    render(nb+L,ll,sp,out,outline=[name(l['key']) for l in L]).save(f'out/{tag}.png')
if __name__=='__main__':
    see('strip',['58a','58b','58c','60w','54b'],1500); see('171_162',['171shift','162affine'],1500)
