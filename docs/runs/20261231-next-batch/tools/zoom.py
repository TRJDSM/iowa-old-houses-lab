from cut import *
import sys
N=json.load(open('N.json')); by={name(l['key']):l for l in N.values()}; A=[x for x in R_()]; A=[x for x in A if os.path.exists(path(x))]
aft=[x for x in A if name(x['key']) not in by]+list(N.values())
T=[('58 top',uv2ll(lay('58b'),(.5,.03)),110),('57c/58c top',uv2ll(lay('58c'),(.45,.05)),130),('172 shed',uv2ll(lay('171'),(.95,.48)),90),('77 NW',uv2ll(lay('77'),(.05,.05)),120),('58c/60w',uv2ll(lay('60w'),(.02,.6)),110),('Vine corner',uv2ll(lay('171'),(.9,.08)),130),('54/33',uv2ll(lay('54b'),(.85,.9)),150),('27/29',uv2ll(lay('29'),(.15,.3)),140)]
fetch(A if 0 else [])
W=Image.new('RGB',(2040,4*520),'white'); d=ImageDraw.Draw(W)
for i,(t,c,s) in enumerate(T):
    a=render(A,c,s,500); b=render(aft,c,s,500); x,y=(i%2)*1020,(i//2)*520; W.paste(a,(x,y+18)); W.paste(b,(x+505,y+18)); d.text((x+4,y),t+'   left: live now   right: new',fill='blue',font_size=15)
W.save('out/zoom.png')
