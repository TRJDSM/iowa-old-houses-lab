"""Run from data/key1901 with Python, Pillow and NumPy."""
import numpy as np,json,math,csv,os,subprocess
from PIL import Image,ImageDraw
src='https://tile.loc.gov/image-services/iiif/service:gmd:gmd415m:g4154m:g4154dm:g0262919010{0}:02629_0{0}_1901-0000/full/3000,/0/default.jpg'
controls=json.load(open('controls.json'))
# Boundaries on a 1200 pixel wide copy. Keep map content, omit decorative marginalia.
cut=[[(95,1002),(306,997),(306,716),(327,716),(327,660),(376,660),(376,605),(449,605),(449,555),(505,555),(505,412),(470,412),(470,345),(550,345),(588,369),(718,345),(751,352),(759,412),(850,483),(928,483),(1002,536),(1071,630),(965,800),(919,897),(974,1122),(932,1197),(857,1318),(797,1321),(734,1196),(688,1147),(565,1109),(391,1252),(377,1200),(454,1116),(95,1105)],
[(50,17),(590,17),(590,313),(740,346),(810,380),(920,402),(920,530),(1190,530),(1190,1410),(22,1410),(22,1055),(265,1055),(314,826),(364,786),(352,709),(432,561),(456,456),(304,394),(207,390),(203,314),(46,310)]]
def merc(lon,lat):return [lon,math.degrees(math.asinh(math.tan(math.radians(lat))))]
def geo(x,y):return [math.degrees(math.atan(math.sinh(math.radians(y)))),x]
layers=[]; corners=[]
with open('comparison.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow(['volume','sheet','label x','label y','lat','lon','center difference m'])
 sheets=json.JSONDecoder().raw_decode(open('../../review.html').read().split('const SHEETS=')[1])[0] if os.path.exists('../../review.html') else None
 for v,poly in enumerate(cut,1):
  path=['0000.jpg','vol2.jpg'][v-1]
  if not os.path.exists(path):subprocess.run(['curl','-fsSL',src.format(v),'-o',path],check=True)
  im=Image.open(path).convert('RGBA');mask=Image.new('L',im.size)
  ImageDraw.Draw(mask).polygon([(round(x*2.5),round(y*2.5)) for x,y in poly],fill=255);im.putalpha(mask)
  pts=controls[str(v)]
  X=np.array([[x,y,1] for x,y,*_ in pts]);Y=np.array([merc(lon,lat) for x,y,lon,lat,name in pts])
  def fit(X,Y):
   w=np.ones(len(X))
   for _ in range(8):
    B=np.linalg.lstsq(w[:,None]*X,w[:,None]*Y,rcond=None)[0]
    w=1/np.maximum(40,np.linalg.norm(X@B-Y,axis=1)*83400)
   return B
  B=fit(X,Y)
  loo=[np.linalg.norm(x@fit(np.delete(X,i,0),np.delete(Y,i,0))-Y[i])*83400 for i,x in enumerate(X)]
  errors=[]
  for i,x,y in np.loadtxt('checks',dtype=int):
   if v!=1+int(i>100):continue
   lat,lon=geo(*([x,y,1]@B))
   t=[s['a'] for s in sheets if int(s['id'][-4:])==i] if sheets else [a for n,_,a in json.load(open('raw.json')) if n==i]
   if len(t)!=1:continue
   c=np.mean(t[0][1:],axis=0)
   dist=np.linalg.norm(([lat,lon]-c)*[111000,83400]);errors.append(dist)
   out.writerow([v,i,x,y,round(lat,7),round(lon,7),round(dist,1)])
  print(v,len(X),'LOO m',np.percentile(loo,[50,90]),len(errors),'label m',np.percentile(errors,[50,90,100]))
  corners.extend([[x,y,1]@B for x,y in poly]);layers.append((im,B))
 west,south=np.min(corners,axis=0);east,north=np.max(corners,axis=0)
 step=(east-west)/4200;h=round((north-south)/step)
 canvas=Image.new('RGBA',(4200,h))
 for im,B in layers[::-1]:
  T=np.array([[step,0,0],[0,-step,0],[west,north,1]])@np.linalg.inv(np.c_[B,[0,0,1]])
  canvas.alpha_composite(im.transform(canvas.size,Image.Transform.AFFINE,(T[:,:2].T*2.5).flatten(),Image.Resampling.BICUBIC))
 canvas.save('index1901.webp',quality=88,method=5)
 canvas.thumbnail((700,680));canvas.save('preview.png')
 print(json.dumps([geo(west,north-h*step),geo(east,north)]))
