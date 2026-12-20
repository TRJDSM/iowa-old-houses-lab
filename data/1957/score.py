import numpy as np,json,csv
layers=json.load(open('layers.json'))
points=json.load(open('controls.geojson'))['features']
writer=csv.writer(open('validation.csv','w'))
writer.writerow(['page','id','method','n','median_held_out_ft','max_held_out_ft'])
scores=[]
for l in layers:
 p=[f for f in points if f['properties']['layer']==l['id']]
 row=[l[k] for k in ['page','id','method','count']]
 if len(p)<4 or l['method']!='poly1':
  writer.writerow(row+['','']);continue
 X=np.array([f['properties']['image']+[1] for f in p])
 lon,lat=np.radians([f['geometry']['coordinates'] for f in p]).T
 Y=np.array([lon,np.arcsinh(np.tan(lat))]).T*6378137
 e=[]
 for i in range(len(X)):
  keep=np.arange(len(X))!=i
  beta,_,rank,_=np.linalg.lstsq(X[keep],Y[keep],rcond=None)
  if rank==3:e.append(np.linalg.norm(X[i]@beta-Y[i])*np.cos(lat[i])/0.3048)
 if len(e)!=len(X):writer.writerow(row+["",""]);continue
 writer.writerow(row+[round(np.median(e),2),round(max(e),2)])
 scores.append((np.median(e),l['page']))
print(len(scores),np.median([v for v,_ in scores]),sorted(scores)[:4],sorted(scores)[-5:])
