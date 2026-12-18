"""Targeted screen evidence from original browser buffer pixels, nearest-neighbor enlargement."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os,sys,json,numpy as np
from shapely.geometry import Polygon
sys.path.insert(0,'scripts')
import lab_coordinates as c

cache=Path(os.environ.get('OIH_CACHE_DIR','~/oih-cache')).expanduser()/'verify-45457'
folder=cache/sys.argv[1]
out=Path(sys.argv[2])
records=json.loads((out/'safari.json').read_text())['states']
sheets=json.load(open('data/baseline-1901.json'))['sheets']
base=next(x for x in sheets if x['id'].endswith('0073'))
def geom(sheet,uv):
    return Polygon(c.grid_xy(c.viewer_web(sheet['a'],uv)))
# Conservative envelope around the May building from the JP2 preview.
box=geom(base,[[.008,.167],[.043,.167],[.043,.224],[.008,.224]])
print('Nearest other static footprint in grid metres',min((box.distance(geom(s,s.get('k',[[0,0],[0,1],[1,1],[1,0]]))),s['id']) for s in sheets if s!=base))
chart=Image.new('RGB',(930,684),'white')
draw=ImageDraw.Draw(chart)
title=ImageFont.load_default(size=18)
font=ImageFont.load_default(size=15)
draw.text((12,8),'Safari 18.6   /   1901 Des Moines     |     Same final zoom and source, different first load',fill='black',font=title)
draw.text((12,39),'Original JP2 detail',fill='black',font=font)
draw.text((279,39),'Zoom 15 first',fill='black',font=font)
draw.text((607,39),'Zoom 18 first',fill='black',font=font)
chart.paste(Image.open(cache/'house.png').crop((0,95,188,355)),(15,68))
def panel(state,n,uv,size,pos,magnify):
    rec=records[state]
    a=np.array([[p['x'],p['y']] for p in rec['sheets'][n]['rounded']])
    p=((a[0]+uv@(a[1:]-a[0]))*rec['ratio']).astype(int)
    im=Image.open(folder/(state+'-both.png')).convert('RGBA')
    alpha=im.getpixel(tuple(p))[3]
    w,h=size
    x,y=p
    cut=im.crop((x-w//2,y-h//2,x+w//2,y+h//2))
    rgb=Image.new('RGB',cut.size,'#cad8e2');rgb.paste(cut,mask=cut.getchannel('A'))
    chart.paste(rgb.resize((w*magnify,h*magnify),Image.Resampling.NEAREST),pos)
    print(state,n,uv,tuple(map(int,p)),alpha)
    draw.text((pos[0],pos[1]+h*magnify+5),f'{state}   canvas ({x}, {y})   alpha {alpha}/255',fill='black',font=font)
for i,state in enumerate(['2-0','3-1']):
    panel(state,'73',[.028,.202],(22,18),(278+326*i,68),14)
draw.text((12,365),'73   /   South of May, near the 1500 label. Zoom 15, DPR 2. Yellow footprint clipped at left.',fill='black',font=title)
for i,state in enumerate(['0-1','1-0']):
    panel(state,'63',[.15,.018],(144,58),(14+457*i,407),3)
draw.text((12,615),'63   /   13th Street near Clark. Zoom 18, DPR 1. Compare the right margin of the pair.',fill='black',font=title)
draw.text((12,653),'Blue-gray = transparent canvas. Enlarged pixels. Maps: Library of Congress, Geography and Map Division.',fill='black',font=font)
chart.save(out/'edges.png')
