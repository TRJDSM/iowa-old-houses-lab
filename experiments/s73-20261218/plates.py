"""Comparison plots. Sample equal Web Mercator frames from identical paper and aerial rasters."""
from score import *
from functools import lru_cache
from PIL import ImageEnhance
review=read('../renderer-20261218/results.json')['rectangles']
W='#f8f6ee';N='#142d39';teal='#006b73';gold='#ffcb65';red='#bb3f24'
@lru_cache(2)
def paper(n):
    im=scan(n,rec[n]['sourcePixels'])
    return ImageOps.autocontrast(im,cutoff=.15,preserve_tone=True)
@lru_cache(1)
def ortho(k):
    return Image.open(path(k)).convert('RGB')
def frame(b,w):
    x,y,X,Y=b
    return np.array([x,y]),w/(X-x),(w,round((Y-y)*w/(X-x)))
def render(b,w,n,k=best,lines=True):
    st,z,sz=frame(b,w)
    if isinstance(n,int):
        srcim=paper(n)
        P=pix(viewer_web(anc[k] if n==73 else a[n],basis))
        inv=np.linalg.inv(P[1:]-P[0])
        q=((st+basis/z-P[0])@inv)*srcim.size
        C=np.stack([q[1]-q[0],q[2]-q[0],q[0]],axis=1)
        im=srcim.transform(sz,Image.Transform.AFFINE,C.ravel(),Image.Resampling.BICUBIC,fillcolor=W)
        r=review.get(str(n),{}).get('reviewed',dict(x=0,y=0,w=1,h=1))
        x,y=r['x'],r['y'];X=x+r['w'];Y=y+r['h']
        if n==63:X=min(X,sheets[n]['k'][1][0])
        mask=Image.new('L',sz)
        corners=(pix(viewer_web(anc[k] if n==73 else a[n],[[x,y],[X,y],[X,Y],[x,Y]]))-st)*z
        ImageDraw.Draw(mask).polygon([tuple(p) for p in corners],255)
        im=Image.composite(im,Image.new('RGB',sz,'#dde2de'),mask)
    else:
        im=ortho(n).transform(sz,Image.Transform.AFFINE,[1/z,0,st[0],0,1/z,st[1]],Image.Resampling.BICUBIC)
    if lines:drawpar(im,st,z,teal if isinstance(n,int) else '#77ffff')
    return im
def label(im,x,y,t,size=17,col=W,b=True):
    ImageDraw.Draw(im).text((x,y),t,fill=col,font=font(size,b),anchor='lt')
def plate(file,title,sub,rows,w=620):
    h=[frame(b,w)[2][1] for b,r in rows]
    width=32+len(rows[0][1])*(w+12)
    out=Image.new('RGB',(width,144+sum(h)+len(h)*49),N)
    label(out,20,16,title,29)
    label(out,20,57,sub,17,gold,False)
    y=88
    for (b,row),height in zip(rows,h):
        for i,(t,n,k) in enumerate(row):
            x=20+i*(w+12)
            im=render(b,w,n,k)
            label(out,x,y+2,t,18)
            out.paste(im,(x,y+28))
            if i==0:
                length=100 if b[2]-b[0]>500 else 50
                px=length*frame(b,w)[1]/read('challenge.json')['feetPerReferencePixel']
                d=ImageDraw.Draw(out);yy=y+height+15
                d.rectangle((x,yy-20,x+px+82,yy+10),N)
                d.line((x+10,yy,x+10+px,yy),W,3)
                label(out,x+18+px,yy-10,f'{length} ft',14)
        y+=height+49
    label(out,20,y,'North up    /    LOC Sanborn 1901 vol. 1    •    Iowa 2017 parcel edges in teal or cyan    •    Aerials via Iowa State GIS Support & Research Facility',14,W,False)
    label(out,20,y+22,'Matched frames within each row    /    Gray outside source or mask    /    Experimental only    /    No dynamic trim',14,gold,False)
    out.save(D/(file+'.jpg'),quality=93,subsampling=0)
pair=[('73   /   Original',73,'original'),('73   /   Axis trial',73,best)]
def allplates():
    plate('overview','Sheet 73    /    The same parcel grid under both placements','May at top, Clark at bottom. Follow the alley ends, the west frontage and the north–south divisions near 13th.',
          [((623,178,1693,1375),pair)],885)
    plate('clark','Clark Street    /    The two sides tell different stories','Compare the ink with the teal parcel corners. The southern mouth on 73 remains east of 63 at 14th.',
       [(b,pair+[('63   /   Fixed',63,best)]) for b in [(882,1100,1142,1300),(1374,1100,1634,1300)]],535)
    b=(990,603,1590,985)
    plate('college','College to Norton    /    Follow the alley and the house rows','At 13th the lots now face the side street. Roof continuity and foundation survival are unresolved.',
        [(b,pair),(b,[('1950s   /   Later occupation','1950',best),('2023–25 layer   /   Modern roofs','2023_2025_nc',best)])],810)
    b=(929,887,1579,1277)
    plate('south','Norton to Clark    /    Broken alley, small structures and changing lots','Check the small building west of the first lot, the dashed alley across the large parcel and the row facing 13th.',
        [(b,pair),(b,[('1930s   /   Later street pattern','1930',best),('2023–25 layer   /   School and 14th','2023_2025_nc',best)])],810)
    plate('edges','Boundary audit    /    Fixed neighboring sheets','Top row follows the same Washington corner. Below, compare both sides of 13th at Forest. Each row has its own scale.',
        [((1470,180,1700,396),[('73   /   Axis trial',73,best),('74   /   Fixed',74,best),('80   /   Fixed',80,best)]),
         ((1390,1620,1720,1900),[('63   /   Fixed',63,best),('69   /   Fixed',69,best),('Modern   /   Different frontage widths','2023_2025_nc',best)])],510)
def support():
    b=(620,170,1690,1370);w=880
    st,z,sz=frame(b,w)
    out=Image.new('RGB',(w+414,sz[1]+114),N)
    label(out,20,15,'Sheet 73    /    Where the evidence reaches',28)
    label(out,20,54,'Arrows point to the parcel reference, magnified 2×. Symbols mark predicted points. North up.',17,gold,False)
    im=render(b,w,73,best,False)
    im=Image.blend(im,Image.new('RGB',sz,'white'),.48)
    d=ImageDraw.Draw(im)
    def pos(o):return (pix(viewer_web(anc[best],o['uv']))-st)*z
    hull=Polygon([pos(o) for o in training]).convex_hull
    hatch=Image.new('L',sz);hd=ImageDraw.Draw(hatch)
    for i in range(-sz[1],sz[0],14):hd.line((i,0,i+sz[1],sz[1]),52)
    hd.polygon(list(hull.exterior.coords),0)
    im.paste(Image.new('RGB',sz,N),mask=hatch)
    d.line(list(hull.exterior.coords),teal,2)
    x=w+42
    y=99
    t=read('reserved.json')
    for k,o in {**{k:o for k,o in O.items() if o['n']==73},**t}.items():
        v=pos(o);end=v+2*((np.array(o['target'])-st)*z-v)
        col=red if o['group']=='Clark' else '#303995' if k in t else teal
        d.line([tuple(v),tuple(end)],col,3)
        if np.linalg.norm(end-v)>10:
            q=(v-end)/np.linalg.norm(v-end)*10
            r=np.array([q[1],-q[0]])*.45
            d.polygon([tuple(end),tuple(end+q+r),tuple(end+q-r)],col)
        u,h=v
        if k in t:
            d.rectangle((u-5,h-5,u+5,h+5),col)
            d.text((u,h-10),k,font=font(16,True),fill=col,anchor='mb',stroke_width=2,stroke_fill='white')
        elif col==red:d.polygon([(u,h-8),(u-7,h+6),(u+7,h+6)],col)
        else:d.ellipse((u-6,h-6,u+6,h+6),col)
    out.paste(im,(18,88))
    for line in ['TEAL   •   Eight training corners','BLUE   ■   Seven new alley checks','RUST   ▲   Exposed Clark diagnostics','','Hatching marks extrapolation','outside the street fit. The interior','also contains untested properties.','','Check         Original            Trial']:
        label(out,x,y,line,18,gold if y<200 else W);y+=33
    data=read('score.json')['scores']
    for k in t:
        label(out,x,y,k,18)
        for dx,m in [(117,'original'),(254,best)]:label(out,x+dx,y,f"{np.linalg.norm(data[m]['EN'][k]):.1f} ft",18,W,False)
        y+=33
    for line in ['','South of Clark at 14th','Two corners still ~26 ft east.','','Observed agreement only','One shared parcel lineage.','No accuracy interpolation.','','100 ground feet']:
        label(out,x,y,line,18,gold if '14th' in line or 'only' in line else W,False);y+=32
    ImageDraw.Draw(out).line((x,y,x+100*z/read('challenge.json')['feetPerReferencePixel'],y),W,4)
    out.save(D/'support.jpg',quality=93,subsampling=0)
if __name__=='__main__':support();allplates()
