"""Prepare five sources in memory. No extraction or writes to the earlier run."""
import hashlib, io, json, re, runpy, sys
from pathlib import Path
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'scripts'))
cache=runpy.run_path(str(root/'scripts/lab-cache.py'))
cache['guard'](64*1024**2)
folder=cache['ROOT']/'verify-45457'
old=root/'docs/runs/20261218T0326Z-verification'
log=json.loads((old/'safari.json').read_text())
html=(root/'review.html').read_text()
assert hashlib.sha1(b'blob %d\0'%len(html.encode())+html.encode()).hexdigest()=='7bf06210e198b0c6c93ca94ddfa660a86dc10e0c'
renderer=html[html.index('const SCV='):html.index('window.SHEETS_=')]
def label(s):return str(int(s['id'][-4:]))+s.get('part','')
sheets={label(s):s for s in json.loads(re.search('const SHEETS=(.*?);',html)[1]) if label(s) in ('63','73','64n','69','79')}
def sha(b):return hashlib.sha256(b).hexdigest()

def conservative(im):
    # Only a continuous outer strip dark across >=90% of a side's middle 94%.
    # Never search through intervening paper. Leave one pixel inside the frame.
    gray=np.asarray(im.convert('L'))
    def depth(lines):
        h,w=lines.shape
        band=lines[:int(.02*h)+1,round(.03*w):round(.97*w)]
        stop=np.flatnonzero((band<90).mean(axis=1)<.90)
        return max(0,int(stop[0])-1) if len(stop) else 0
    t,b,l,r=map(depth,[gray,gray[::-1],gray.T,gray.T[::-1]])
    w,h=im.size
    return dict(x=l/w,y=t/h,w=(w-l-r)/w,h=(h-t-b)/h)

def inputs():
    assets={};spec={}
    for ext,digest in log['assets'].items():
        data=(folder/f'leaflet.{ext}').read_bytes()
        assert sha(data)==digest
        assets['leaflet.'+ext]=data
    for n,s in sheets.items():
        assert s['r']=='full'
        photos={}
        for w in [150,200,900,1800 if n=='63' else 1900,2400]:
            src=log['sources'].get(f'{n}-{w}')
            if src:
                data=(cache['ROOT']/src['file']).read_bytes()
                assert sha(data)==src['sha256']
                photos[w]=data
        if not photos:
            original=cache['scan'](s['id'])
            with Image.open(original['path']) as jp2:
                jp2.thumbnail((2400,3000),Image.Resampling.LANCZOS)
                for w in [2400,200]:
                    buf=io.BytesIO()
                    jp2.resize((w,round(w*jp2.height/jp2.width)),Image.Resampling.LANCZOS).save(buf,'JPEG',quality=90)
                    photos[w]=buf.getvalue()
        with Image.open(io.BytesIO(photos[2400])) as im:
            assert im.width==2400
            spec[n]=dict(anchors=s['a'],mask=s.get('k'),frame=conservative(im),size=im.size,
                         kind='LOC' if n in ('63','73') else 'JP2 derivative',
                         digests={w:sha(b) for w,b in photos.items()})
        for w,b in photos.items():assets[f'{n}-{w}.jpg']=b
    return assets,spec
