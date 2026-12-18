from common import *
rings={f["attributes"]["OBJECTID"]:f["geometry"]["rings"] for f in json.load(open(path("parcels")))["features"]}
def compute():
    out={}
    for name,x,y,addr,roof in [('1620',[2089,464],1737241,'1620 13TH ST',[1518,414]),
                              ('1318 May rival',[1660,534],1737228,'1320 MONDAMIN AVE',[1311,442]),
                              ('1320 Norton',[1568,2010],1737228,'1320 MONDAMIN AVE',[1311,442])]:
        lat,lon,yr,_=next(p for p in pins if p[3]==addr)
        data={}
        for k in ('original',best):
            w=place(73,x,k);p=pix(w)
            data[k]=dict(pixel=p,pinEN=ft(w)-ft(ll([lon,lat])),roofEN=ft(w)-ft(web(roof)),
              parcel=[i for i,q in par.items() if Polygon(q).contains(Point(p)) and sum(Polygon(pix(ll(r))).contains(Point(p)) for r in rings[i])%2],
              eastAndNorthEdgeFt=[(max(par[y][:,0])-p[0])*1.178,(p[1]-min(par[y][:,1]))*1.174])
        out[name]=dict(ink=x,address=addr,year=yr,roofProxy=roof,targetParcel=y,models=data)
    (here/'houses.json').write_text(json.dumps(out,indent=2,default=lambda a:a.tolist()))
if __name__=='__main__':compute()
