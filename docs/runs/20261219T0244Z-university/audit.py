from compare import *
out={}
# Actual first-run delivered crop versus normalized archive coordinates.
for k in ['65c','65a','67']:
    o=next(e for e in read('../../../data/controls/north-screen-'+('01' if k=='67' else '02')+'.json')['entries'] if e['key'].endswith(k[:2]+':'+k[2:]))
    r=cache['fetch'](o['source'],'jpg',8)
    im=Image.open(r['path']).convert('L')
    assert list(im.size)==o['sourcePixels']
    ref=Image.open('/tmp/u'+k[:2]+'.png').convert('L')
    if k=='65c':ref=ref.crop((0,1775,672,2817))
    if k=='65a':ref=ref.crop((672,0,2400,2817))
    ref=ref.resize(im.size)
    a1=np.asarray(im,dtype=float);a2=np.asarray(ref,dtype=float)
    # Quarter windows, independent integer lags for each, remove global tone.
    lags=[]
    w,h=im.size
    for i in [w//4,3*w//4]:
        for j in [h//4,3*h//4]:
            t=a1[j-122:j+122,i-122:i+122]
            def corr(x,y):
                v=a2[j-122+y:j+122+y,i-122+x:i+122+x]
                return np.mean((t-t.mean())*(v-v.mean()))/(t.std()*v.std())
            lags.append(max((round(float(corr(x,y)),4),x,y) for x in range(-4,5) for y in range(-4,5)))
    out[k]=dict(sha256=r['sha256'],sameBytes=r['sha256']==o['sha256'],windows=lags)
    print(k,out[k])
save('delivery.json',out)
