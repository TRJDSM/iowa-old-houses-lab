"""Run beside masks.geojson with Python 3 and Shapely 2."""
import csv,json,math,sys
from shapely.geometry import shape,Polygon
from shapely.ops import transform

def merc(lon,lat):
    return math.radians(lon),math.asinh(math.tan(math.radians(lat)))

src=open(sys.argv[1] if len(sys.argv)>1 else '../../review.html').read()
sheets=json.JSONDecoder().raw_decode(src.split('const SHEETS=')[1])[0]
regions={r['slug']:r for r in json.load(open('layers.json'))}
masks=[(regions[f['properties']['layer']],transform(merc,shape(f['geometry'])).buffer(0))
       for f in json.load(open('masks.geojson'))['features']]
with open('crosswalk.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['1901 sheet','part','source region','1957 volume','1957 page','layer ID','percent of 1901 footprint','source'])
    matched=0
    for s in sorted(sheets,key=lambda x:(x['id'],x.get('part',''))):
        a,b,d=[merc(lon,lat) for lat,lon in s['a']]
        def project(u,v):
            return tuple(i+u*(j-i)+v*(k-i) for i,j,k in zip(a,b,d))
        footprint=Polygon([project(*uv) for uv in s.get('k') or [(0,0),(1,0),(1,1),(0,1)]]).buffer(0)
        assert footprint.area>0
        row=[int(s['id'][-4:]),s.get('part',''),s['r']]
        hits=[]
        for r,m in masks:
            if not footprint.intersects(m):continue
            percent=100*footprint.intersection(m).area/footprint.area
            if percent>=1:hits.append((percent,r))
        if hits:matched+=1
        else:w.writerow(row+['','','','',''])
        for share,r in sorted(hits,key=lambda h:-h[0]):
            w.writerow(row+[r['volume'],r['page'],r['id'],round(share,2),'https://oldinsurancemaps.net/layer/'+str(r['id'])])
    print(matched,'of',len(sheets))
