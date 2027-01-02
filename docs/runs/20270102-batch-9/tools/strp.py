from cut import *
# strp.py out w n:x0,y0,x1,y1 ... raw scan crops (percent) scaled to same width w, with percent ticks
o,w,*T=sys.argv[1:]; w=int(w); R=[]
for t in T:
    n,q=t.split(':'); x0,y0,x1,y1=map(float,q.split(',')); l=dict(base(n),k=None,pb=False); fetch([l]); im=img(l); W,H=im.size
    c=im.crop((int(x0*W/100),int(y0*H/100),int(x1*W/100),int(y1*H/100))); s=w/c.width; c=c.resize((w,int(c.height*s))); d=ImageDraw.Draw(c)
    st=1 if x1-x0<=30 else 5
    for i in range(int(x0),int(x1)+1,st): X=(i-x0)*W/100*s; d.line([(X,0),(X,9)],fill='red',width=2); d.text((X+2,8),str(i),fill='red',font_size=12)
    for i in range(int(y0),int(y1)+1,1 if y1-y0<=30 else 5): Y=(i-y0)*H/100*s; d.line([(0,Y),(9,Y)],fill='red',width=2); d.text((11,Y-7),str(i),fill='red',font_size=12)
    d.text((40,20),n,fill='blue',font_size=26); R.append(c)
h=sum(r.height+6 for r in R); I=Image.new('RGB',(w,h),'red'); y=0
for r in R: I.paste(r,(0,y)); y+=r.height+6
I.save(f'out/{o}.png')
