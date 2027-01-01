import sys
from rep import *
def th(n,w=620,full=True):
    l=fullplane(n) if full else layer(key(n)); fetch([l]); im=img(l); h=round(w*im.height/im.width); t=im.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(t)
    for i in range(1,20):
        c=(255,0,0) if i%2==0 else (120,160,255); d.line((i*w/20,0,i*w/20,h),fill=c); d.line((0,i*h/20,w,i*h/20),fill=c)
        if i%2==0: d.text((i*w/20+1,0),str(i*5),fill='red',font_size=12); d.text((0,i*h/20),str(i*5),fill='red',font_size=12)
    o=Image.new('RGB',(w,780),'white'); o.paste(t,(0,16)); ImageDraw.Draw(o).text((3,0),n,fill='blue',font_size=14); return o
ns=sys.argv[2].split(','); R=[th(n) for n in ns]; W=Image.new('RGB',(630*3,790*((len(R)+2)//3)),'white')
for i,r in enumerate(R): W.paste(r,((i%3)*630,(i//3)*790))
W.save(f'out/{sys.argv[1]}.png')
