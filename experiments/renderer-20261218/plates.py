"""Compact evidence panels from unmodified Safari crop pixels."""
from inputs import cache,here
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
d=cache['ROOT']/sys.argv[1]
ink='#182e36';muted='#445d64';accent='#07695c';paper='#f8f6ef';blank='#cbd8de'
def text(x,y,value,size=18,bold=False,color=ink):
    path=Path('/System/Library/Fonts/Supplemental')/('Arial Bold.ttf' if bold else 'Arial.ttf')
    font=ImageFont.truetype(str(path),size) if path.exists() else ImageFont.load_default(size=size)
    assert x+draw.textlength(value,font=font)<board.width,(x,value)
    draw.text((x,y),value,font=font,fill=color)
def begin(height,n,title,detail):
    global board,draw
    board=Image.new('RGB',(1600,height),paper)
    draw=ImageDraw.Draw(board)
    text(40,24,'DES MOINES    /    1901 SANBORN    /    RENDERING STUDY                                      '+n,17,True,accent)
    text(40,55,title,38,True)
    text(40,108,detail,21,False,muted)
def panel(x,y,w,h,name,box=None):
    im=Image.open(d/(name+'.png')).convert('RGBA')
    if box:im=im.crop(box)
    bg=Image.new('RGB',im.size,blank);bg.paste(im,mask=im.getchannel('A'))
    board.paste(bg.resize((w,h),Image.Resampling.LANCZOS),(x,y))
def finish(filename):
    draw.line((40,board.height-57,1558,board.height-57),fill='#a5b4b6',width=2)
    text(40,board.height-40,'Blue-gray = transparent canvas.    |    Safari 18.6    |    Sanborn Map Company, 1901. Library of Congress, Geography and Map Division, Sanborn Maps Collection.',16,False,muted)
    board.save(here/filename,quality=90,subsampling=0,optimize=True)
begin(1100,'01    /    02','A stable cut can still remove a building','Same anchors, static masks and 2,400-pixel images in every column. Only the automatic edge treatment changes.')
columns=['Current PBX','PBX disabled','Fixed PBX','Dark frame only','Reviewed edges']
modes=['control','off','fixed','frame','reviewed']
for i,label in enumerate(columns):
    x=40+306*i
    text(x,159,label,23,True,accent if i==4 else ink)
    if i==4:draw.line((x,190,x+294,190),fill=accent,width=4)
for y,k,heading,caption in [
    (238,'may','73   /   May Street building and address 1500','Yellow pixels retained in this crop, relative to PBX disabled. This measures visible ink, not surveyed area.'),
    (516,'street','63   /   13th Street margin','The current 900-pixel first load removes the dashed line. Disabling PBX adds a black scanner strip.'),
    (778,'join','63 + 69   /   Same edge with its neighbor','The reviewed cut clears both scanner strips and reveals the small structure below. Two displaced dashed lines remain.')]:
    text(40,y-36,heading,21,True)
    for i,m in enumerate(modes):
        x=40+i*306
        src='other' if k=='street' and i==0 else m
        panel(x,y,294,196,k+'-'+src)
        if k=='may':text(x,y+201,['9.8%','100%','20.7%','100%','100%'][i],19,True,accent)
    text(40,y+(228 if k=='may' else 205),caption,17,False,muted)
text(40,1009,'Current PBX starts at 200 px except the isolated street example (900 px). Reviewed edges use a local exception for Sheet 69.',17,False,muted)
finish('comparison.jpg')
begin(1120,'02    /    02','What survives at neighboring boundaries?','Matched crops separate inherited mask cuts, competing annotations and image resolution. No geographic corrections were made.')
for row,(labels,names,caption) in enumerate([
 (['63   /   Source before static mask','64n   /   Source before static mask','Composite   /   Static masks retained'],['gordon-first','gordon-second','gordon-reviewed'],'Near Gordon: compare the repeated house outlines and lot lines. No transparent gap in this crop, but the drawings differ.'),
 (['73   /   May Street','79   /   Opposite frontage','Composite   /   Reviewed edges'],['north-left','north-right','north-reviewed'],'The scale bar and lettering compete with the other sheet. Complete pixel coverage can still be hard to read.'),
 (['73   /   900 px source','73   /   2,400 px source','63 + 73   /   Clark at 14th'],['may-soft','may-reviewed','clark14-reviewed'],'Compare the address and small ink strokes at left and center. At right, repeated street labeling persists across the join.')]):
    y=164+row*295
    for i,name in enumerate(names):
        x=40+511*i
        text(x,y,labels[i],20,True,accent)
        panel(x,y+31,496,217,name,[(0,55,528,286),(0,113,528,344),(0,0,528,231) if i==2 else (134,0,494,158)][row])
    text(40,y+255,caption,18,False,muted)
finish('boundaries.jpg')
