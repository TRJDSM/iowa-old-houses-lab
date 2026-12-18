// Fresh iframe per sequence. Only the environment, viewport and image origin vary.
const wait = ms => new Promise(resolve=>setTimeout(resolve,ms))
async function send(name,body) {
  const r=await fetch(name,{method:'POST',body})
  if(!r.ok) throw Error(name+' rejected')
}
async function capture(name,canvas) {
  const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'))
  if(!blob) throw Error('canvas unavailable')
  await send(name+'.png',blob)
}
async function replay() {
  const [width,height,dpr,zooms]=config
  if(innerWidth!==width||innerHeight!==height||devicePixelRatio!==dpr) throw Error('viewport mismatch')
  const map=L.map('map',{zoomControl:false,attributionControl:false,zoomAnimation:false})
  map.createPane('old')
  const center=[41.60584,-93.6350]
  map.setView(center,zooms[0])
  const scv=new SCV(sheets.map(s=>({u:s.id.slice(-2)+'/2400,/default.jpg',c:s.a,k:s.k})),{pane:'old'}).addTo(map)
  for(let j=0;j<3;j++){
    const start=performance.now(), z=zooms[j], id=sequence+'-'+j
    if(j) map.setView(center,z,{animate:false})
    while(scv._S.some(t=>t.pend||!t.img)){
      if(performance.now()-start>20000||scv._S.some(t=>t.fails)) throw Error('incomplete '+id)
      await wait(30)
    }
    await wait(100)
    const cv=scv._cv, rect=cv.getBoundingClientRect()
    const info={ua:navigator.userAgent,leaflet:L.version,width,height,dpr,z,ratio:scv._r,
      center:map.getCenter(),origin:map.getPixelOrigin(),offset:scv._mn,
      canvas:[rect.x,rect.y,rect.width,rect.height,cv.width,cv.height],
      loadMs:Math.round(performance.now()-start),sheets:{}}
    await capture(id+'-both',cv)
    for(const t of scv._S){
      const n=t.u.slice(0,2)
      const only=document.createElement('canvas')
      only.width=cv.width;only.height=cv.height
      SCV.prototype._draw.call({_m:map,_cv:only,_r:scv._r,_S:[t],_mn:scv._mn})
      await capture(id+'-'+n,only)
      only.width=only.height=0
      info.sheets[n]={width:t.img.naturalWidth,height:t.img.naturalHeight,
        retained:t.pb,current:window.PBX(t.img),loaded:t.img.complete,failures:t.fails||0,
        rounded:t.c.map(p=>map.latLngToLayerPoint(p).subtract(scv._mn)),
        continuous:t.c.map(p=>map.project(p).subtract(map.getPixelOrigin()).subtract(scv._mn))}
    }
    await send(id+'.json',JSON.stringify(info))
    parent.document.title='Captured '+id
  }
  map.remove()
  parent.postMessage('done',location.origin)
}
replay().catch(async e=>{await send('error',String(e)+' '+e.stack);parent.postMessage('stop',location.origin)})
