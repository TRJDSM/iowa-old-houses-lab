from sources import *
from geo import np,viewer_web,ll,ImageDraw,Polygon
from solve import ft
src=read('sources.json')
def hit(k):
    s=src[k];a='jpg' if 'jpg' in s else 'json'
    r=cache['hit'](dict(type='https',url=s.get('jpg',s['url']),kind=a),a)
    assert r['sha256']==s.get('digest',s['sha256'])
    return r['path']
ext=src['1950']['extent']
assert ext==src['2023_2025_nc']['extent']
origin=np.array([ext['xmin'],ext['ymax']])
step=(np.array([ext['xmax'],ext['ymin']])-origin)/src['1950']['size']
def pix(w):return (w-origin)/step
def web(p):return origin+step*np.array(p)
P={f['attributes']['OBJECTID']:pix(ll(f['geometry']['rings'][0])) for f in json.load(open(hit('parcels')))['features']}
a={str(e['sheet'])+(e['part'] or ''):e['currentAnchors'] for e in read('../../../data/placement-tracker.json')['entries']}
def uv(k,x,y):
    if k.startswith('64'):return [y/2400,1-x/2817]
    if k=='65c':return [x/672,(y/2817-.63)/.37]
    if k=='65a':return [(x-672)/1728,y/2817]
    return [x/2400,y/src[k]['work'][1]]
def plot(layer=None):
    im=Image.open(hit(layer)).convert('RGB') if layer else Image.new('RGB',(3000,1268),'white')
    d=ImageDraw.Draw(im)
    for i,r in P.items():d.line(list(map(tuple,r)),fill='cyan' if layer else 'black',width=2)
    for y,x,yr,addr in src['pins']:
        i,j=pix(ll([x,y]));d.ellipse((i-5,j-5,i+5,j+5),fill='red')
    for x in range(0,3000,100):
        d.line((x,0,x,1268),'#aaa');d.text((x,600),str(x),'blue',font_size=23)
    for y in range(0,1268,100):
        d.line((0,y,3000,y),'#aaa');d.text((5,y),str(y),'blue',font_size=23)
    im.resize((1500,634)).save('/tmp/blocks.png')
if __name__=='__main__':plot()
