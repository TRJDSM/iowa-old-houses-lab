"""Current footprints in grid metres. These outlines and edges are evidence indexes only."""
from network import geo,name,locked,quant,visible,ties,here,reg
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
S=2
paper='#f8f7f1';ink='#16323c';muted='#425865';teal='#087766';blue='#85b3d5'
im=Image.new('RGB',(1600*S,1020*S),paper)
def text(x,y,t,size=18,bold=False,color=ink):
    p=Path('/System/Library/Fonts/Supplemental')/('Arial Bold.ttf' if bold else 'Arial.ttf')
    f=ImageFont.truetype(str(p),size*S) if p.exists() else ImageFont.load_default(size=size*S)
    assert x*S+draw.textlength(t,font=f)<im.width,t
    draw.text((x*S,y*S),t,font=f,fill=color)
draw=ImageDraw.Draw(im)
text(40,28,'DES MOINES    /    1901 SANBORN    /    CURRENT PLACEMENTS',17,True,teal)
text(40,63,'Where the atlas has measured evidence',39,True)
text(40,120,'Sheet footprints show potential contacts. Lines connect first-run seam records, without claiming independent geographic control.',20,False,muted)
colors=[teal,blue,'#d3d9cc','#ffffff']
for x,c,t in zip([42,335,677,1050],colors,['Human-approved (10)','Other measured in run 1 (32)','Other run 1 attempts (116)','Outside run 1 and unlocked (102)']):
    draw.rectangle((x*S,170*S,(x+19)*S,189*S),fill=c,outline=muted,width=S)
    text(x+30,169,t,17,True)
assert [len(locked),len(quant-locked),len(set(reg)-quant-locked),len(set(geo)-set(reg)-locked)]==[10,32,116,102]
def plot(x,y,w,h,bounds,zoom):
    pane=Image.new('RGB',(w*S,h*S),'#eaf0f1')
    g=ImageDraw.Draw(pane)
    a,b,c,d=bounds
    scale=min(w/(c-a),h/(d-b))*S
    def xy(e,n):return (round((e-a)*scale),round((d-n)*scale))
    def index(k):return 0 if k in locked else 1 if k in quant else 2 if k in reg else 3
    for k in sorted(geo,key=index,reverse=True):
        g.polygon([xy(*p) for p in geo[k].exterior.coords],fill=colors[index(k)],outline='#69818b',width=2 if zoom else 1)
    pos={name(k):xy(*p.centroid.coords[0]) for k,p in geo.items()}
    for key,adj in ties.items():
        for j in adj:
            if j<key: continue
            g.line((pos[name(key)],pos[name(j)]),fill='#934222' if j in visible[key] else '#cb9772',width=4 if zoom else 2)
    if zoom:
        for label in ['73','63','69','74','79','80','66','49','50','67','25','40','28','165','156','162','172','175','176']:
            u,v=pos[label]
            path=Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf')
            f=ImageFont.truetype(str(path),14*S) if path.exists() else ImageFont.load_default(size=14*S)
            radius=16*S
            g.ellipse((u-radius,v-radius,u+radius,v+radius),fill=ink)
            g.text((u,v),label,font=f,anchor='mm',fill='white')
    else:
        g.rectangle([xy(445600,4607200),xy(451100,4603100)],outline=teal,width=4)
    length=500 if zoom else 2000
    g.rectangle((10*S,(h-38)*S,32*S+length*scale,(h-4)*S),fill=paper)
    g.line((20*S,(h-13)*S,20*S+length*scale,(h-13)*S),fill=ink,width=5)
    im.paste(pane,(x*S,y*S))
    text(x+19,y+h-35,'500 m' if zoom else '2 km',14,True)
text(40,222,'Central detail  /  selected placement numbers',21,True)
text(1015,222,'All 260 placements',21,True)
plot(40,260,940,694,(445600,4603100,451100,4607200),True)
plot(1015,260,548,461,(439900,4598300,458500,4613600),False)
text(1016,744,'28 pairs with first-run ties',23,True)
for i,(v,t) in enumerate([('#934222','21 with at least one tie inside both static masks'),('#cb9772','7 with only excluded endpoints on one or both sides')]):
    y=793+36*i
    draw.line((1016*S,y*S,1060*S,y*S),width=5,fill=v)
    text(1070,y-10,t,17)
text(1016,870,'Connections link footprint centers for readability.',17,False,muted)
text(1016,896,'Earlier approval studies are outside the tie count.',17,False,muted)
text(1016,922,'Green box shows the central detail. Grid north is up.',17,False,muted)
text(40,976,'EPSG:26915   /   Static masks before PBX. These are evidence categories, not local accuracy or completeness ratings.',17,False,muted)
im.resize((1600,1020),Image.Resampling.LANCZOS).save(here/'atlas.png',optimize=True)
