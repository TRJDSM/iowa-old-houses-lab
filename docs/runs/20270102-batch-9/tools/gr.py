"""gr.py out n... : whole pages with percent ticks, two across"""
from cut import *
R=[]
for n in sys.argv[2:]:
    b=dict(base(n),k=None,pb=False); fetch([b]); c=img(b).convert('RGB'); c=c.resize((1150,int(c.height*1150/c.width)),Image.LANCZOS); d=ImageDraw.Draw(c)
    for v in range(5,100,5): X=v*11.5; Y=v*c.height/100; d.line([X,0,X,12],fill='red',width=2); d.text((X+2,0),str(v),fill='red',font_size=13); d.line([0,Y,12,Y],fill='red',width=2); d.text((14,Y-7),str(v),fill='red',font_size=13)
    d.text((560,14),n,fill='blue',font_size=24); R.append(c)
H=max(c.height for c in R); W=Image.new('RGB',(1160*len(R)-10,H),'red'); [W.paste(c,(1160*i,0)) for i,c in enumerate(R)]; W.save(sys.argv[1]); print(W.size)
