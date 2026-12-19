from local import *
south=load('south.json')
s=south['parcels'];raw=cache['hit'](dict(type='https',url=s['url'],kind='json'),'json')
assert raw['sha256']==s['sha256']
for f in json.load(open(raw['path']))['features']:
    i=f['attributes']['OBJECTID']
    r=pix(ll(f['geometry']['rings'][0]))
    if i in P:assert np.allclose(P[i],r)
    P[i]=r
src['48']=south['48']
if __name__=='__main__':
    im=Image.new('RGB',(2150,850),'white');d=ImageDraw.Draw(im)
    for i,r in P.items():d.line(list(map(tuple,r-[600,1080])),fill='black',width=2)
    for x in range(600,2750,100):
        d.line((x-600,0,x-600,850),'#ddd');d.text((x-600,415),str(x),'blue',font_size=21)
    for y in range(1100,1930,100):
        d.line((0,y-1080,2150,y-1080),'#ddd');d.text((2,y-1080),str(y),'blue',font_size=21)
    im.resize((1290,510)).save('/tmp/south5.png')
