"""Display edges for the batch. Each new sheet owns a ground polygon; approved margins are trimmed only inside it."""
from sb import *
def pic(ns,out):
    L=[lay(n) for n in ns]; x0,y0,x1,y1=unary_union([g(l,False) for l in L]).bounds; c=np.array([(x0+x1)/2,(y0+y1)/2]); la=math.degrees(2*math.atan(math.exp(-c[1]/6378137))-math.pi/2)
    mpp=(max(x1-x0,y1-y0)*.7477+50)/math.cos(math.radians(la))/out; return lambda pts: Polygon([c+(np.array(p)-out/2)*mpp for p in pts]).buffer(0)
def G_(n,pts): l=lay(n); return to_ground(l,Polygon([(x/100,y/100) for x,y in pts])).buffer(0)
def th(n,pts,w=740):  # thumbnail pixels on the whole scan
    l=fullplane(n); im=img(l); return to_ground(l,Polygon([(x*1.0436/w,y*1.0436/(w*im.height/im.width)) for x,y in pts])).buffer(0)
S_=pic(['58a','58b','58c','60w','54b'],1500); P29=pic(['29'],1400); P48=pic(['48','39'],1400); P197=pic(['197a','197b'],1400)
O={}
O['171']=G_('171',[(1,1.2),(20,4),(20,9.3),(94.5,9.3),(94.5,45.8),(98.2,45.8),(98.2,54.4),(94.5,54.4),(94.5,90.5),(43,90.5),(43,97.5),(1.2,97.5)])
O['162']=G_('162',[(1,0),(99,0),(99,99.2),(1,99.2)])
O['77']=G_('77',[(6.5,1.4),(6.5,9.2),(4.3,10.2),(7.2,39),(7.2,98.5),(97.5,98.5),(97.5,1.4)])
O['29']=P29([(343,168),(1196,172),(1204,1306),(343,1306),(343,540),(286,540),(286,325),(343,325)])
O['35']=th('35',[(40,9),(655,9),(655,822),(40,822)])
O['39']=P48([(351,743),(1048,752),(1050,1343),(350,1338)])
O['54b']=S_([(37.5,790),(325,793),(325,1256),(37.5,1254)])
# 57 to 60 are split because Sanborn drew the numbered streets too narrow. Each part keeps its own position; seams sit in the street.
H58=2807/2400
def u58(n,pts): l=fullplane(n); return to_ground(l,Polygon([(x,y) for x,y in pts]))
def inplane(src,x,dst):  # same ground x on the neighbouring part, at mid height
    return float(toUV(fullplane(dst),to_ground(fullplane(src),Polygon([(x,.5),(x+.001,.5),(x,.501)]))).bounds[0])
ab=inplane('58a',.3165,'58b')-.0005; bc=inplane('58b',.652,'58c')-.0005; cd=inplane('58c',.978,'60w')-.0005; print('seams',ab,bc,cd)
v=lambda q:(q*.96643)/100
O['58a']=u58('58a',[(.008,.0125),(.3165,.0125),(.3165,.963),(.008,.963)])
O['58b']=u58('58b',[(ab,.0125),(.305+.3605*.31,.0125),(.305+.3605*.31,v(2.5)),(.305+.3605*.465,v(2.5)),(.305+.3605*.465,.0125),(.305+.3605*.62,.0125),(.305+.3605*.62,v(2.75)),(.652,v(2.75)),(.652,.963),(ab,.963)])
O['58c']=u58('58c',[(bc,.0135),(.978,.0135),(.978,.95),(bc,.95)])
O['60w']=th('60w',[(x-1437,y) for x,y in [(1437+cd*709,8),(1705,8),(1703,300),(1697,440),(1689,470),(1687,745),(1437+cd*709,745)]])
O['197a']=P197([(481,68),(735,70),(884,296),(864,330),(856,345),(856,893),(480,893)]).union(P197([(480,893),(607,893),(607,945),(480,945)]))
O['197b']=P197([(612,893),(856,893),(856,1312),(612,1312)])
FULL={'35','54b','58a','58b','58c','60w'}
def clean(base,P,keepall=False):
    P=P.buffer(-1.3,join_style=2).buffer(1.35,join_style=2); ps=sorted(getattr(P,'geoms',[P]),key=lambda p:-p.area); big=ps[0]
    if len(ps)>1: print('   ',name(base['key']),'dropped m2',[round(p.area*.56) for p in ps[1:]])
    if big.interiors: print('   ',name(base['key']),'holes',[round(Polygon(i).area*.56) for i in big.interiors])
    uv=toUV(base,Polygon(big.exterior).simplify(.25)); ring=[[round(min(1,max(0,x)),6),round(min(1,max(0,y)),6)] for x,y in list(uv.exterior.coords)[:-1]]; assert Polygon(ring).is_valid,name(base['key'])
    return dict(base,k=ring,pb=False)
def build(TRIM,YIELD=()):
    new={}; 
    for n in O:
        b=fullplane(n) if n in FULL else lay(n); P=O[n].intersection(to_ground(b,box(0,0,1,1)))
        if n=='162': P=P.intersection(g(lay('162'),False).union(G_('162',[(1.8,60),(98.3,60),(98.3,98.8),(1.8,98.8)]))).difference(O['171'])
        for m in YIELD.get(n,()): P=P.difference(g(layer(key(m))).buffer(-.4,join_style=2))
        new[n]=clean(b,P)
    e=new['171']; gap=G_('171',[(12,1.2),(26,1.2),(26,9.6),(12,9.6)]).difference(g(new['162'],False)); w=g(e,False).union(gap.intersection(to_ground(e,box(.012,.012,1,.097))))
    new['171']=clean(lay('171'),w)
    for m,own in TRIM.items():
        b=layer(key(m)); P=g(b)
        for n in own: P=P.difference((g(new[n],False).difference(G_('171',[(96.2,49.6),(99,49.6),(99,55),(96.2,55)])) if m=='172' else g(new[n],False)).buffer(-.3,join_style=2))
        new[m]=clean(b,P)
    return new
TRIM={'172':['171'],'173':['171'],'27':['29'],'76':['77'],'57b':['58a','58b'],'57c':['58b','58c'],'33':['54b']}
YIELD={'35':['34','19'],'39':['47','27','49'],'54b':['43','54a'],'58a':['43'],'58b':['43'],'162':['153','172'],'197a':['203'] and [],'29':['28'],'77':['84a']}
def main():
    new=build(TRIM,YIELD); json.dump(new,open('N.json','w')); return new
if __name__=='__main__':
    N=main(); ids={l['key'] for l in N.values()}; A=[x for x in R_() if x['key'] not in ids]
    fetch(list(N.values()))
    def shot(tag,ns,px,span=None,c=None):
        G=unary_union([g(N[n],False) for n in ns]); x0,y0,x1,y1=G.bounds; cc=((x0+x1)/2,(y0+y1)/2); ll=c or (math.degrees(2*math.atan(math.exp(-cc[1]/6378137))-math.pi/2),math.degrees(cc[0]/6378137)); W=[x for x in A if g(x,False).intersects(G.buffer(200))]; W=[x for x in W if os.path.exists(path(x))]
        render(W+list(N.values()),ll,span or max(x1-x0,y1-y0)*.7477+30,px).save(f'out/n_{tag}.png')
    shot('58',['58a','58b','58c','60w'],1200); shot('e',['171','162'],1500); shot('29',['29'],1100); shot('77',['77'],1100); shot('35',['35'],1000); shot('39',['39'],1000); shot('54',['54b'],900); shot('197',['197a','197b'],1100)
