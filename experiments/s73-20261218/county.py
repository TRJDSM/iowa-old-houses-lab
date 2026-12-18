"""Supplementary Polk Auditor layers. Fixed county host, no personal fields."""
from geo import *
from urllib.request import urlopen
from urllib.parse import urlencode
base='https://atlas.polkcountyiowa.gov/server/Atlas/MapServer/'
def fetch(i,fields):
    url=base+str(i)+'/query?'+urlencode(dict(geometry='-93.63825,41.60388,-93.63375,41.6087',
        geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',
        outSR=4326,f='json',outFields=fields,returnGeometry='true'))
    ident=dict(type='polk-atlas',url=url)
    r=cache['hit'](ident,'json')
    if not r:
        cache['guard'](2097152)
        with urlopen(url,timeout=16) as f:
            assert f.geturl()==url
            r=cache['store'](ident,'json',f,2097152)
    d=json.load(open(r['path']))
    assert d['spatialReference']['wkid']==4326 and not d.get('exceededTransferLimit')
    return dict(url=url,sha256=r['sha256'],count=len(d['features']))
def layer(i):
    p=read('county.json')[str(i)]
    hit=cache['hit'](dict(type='polk-atlas',url=p['url']),'json')
    assert hit['sha256']==p['sha256']
    return json.load(open(hit['path']))['features']
if __name__=='__main__':
    result={}
    for i,f in [(47,','.join(['SDE_LOADER.Subdivisions.'+x for x in ['OBJECTID','PlatID','Recorded_Date']]+['SDE_LOADER.Subdivision.'+x for x in ['SubdivisionName','Book','Page']])),
                (100,'OBJECTID,PlatID,Block,Lot,Partial'),(99,'OBJECTID,Direction,Distance,COGOType'),(102,'OBJECTID,Book,Page,Recorded_Date')]:
        result[str(i)]=fetch(i,f)
        print(i,result[str(i)]['count'])
    save('county.json',result)
