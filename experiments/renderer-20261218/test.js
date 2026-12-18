// Real SCV instances provide the dynamic control and fixed placement geometry.
// Alternative clips are passed to _draw on disposable copies only.
const wait=ms=>new Promise(r=>setTimeout(r,ms))
async function send(name,body){
  const resp=await fetch(name,{method:'POST',body})
  if(!resp.ok) throw Error('post '+name)
}
async function save(name,c){
  await send(name+'.png',await new Promise(resolve=>c.toBlob(resolve,'image/png')))
}
const modes=['control','off','fixed','frame','reviewed']
const config=[[1280,800,1],[1280,800,2],[390,844,3]][profile]
const [W,H,dpr]=config
Object.defineProperty(window,'devicePixelRatio',{value:dpr})
const r=Math.min(dpr,2)
const map=L.map('map',{zoomControl:false,attributionControl:false,zoomAnimation:false})
map.createPane('old')
const center=[41.60584,-93.635]
const canvas=document.createElement('canvas')
function paint(items,mode,origin,w,h,ratio=r){
  if(canvas.width!==w || canvas.height!==h){canvas.width=w;canvas.height=h}
  SCV.prototype._draw.call({_cv:canvas,_m:map,_mn:origin,_r:ratio,
    _S:items.map(t=>({...t,pb:mode==='control'?t.pb:mode==='off'?null:spec[t.n][mode]}))})
  return canvas.getContext('2d')
}
async function load(n,w){
  const i=new Image()
  i.src=n+'-'+w+'.jpg'
  await i.decode()
  if(i.naturalWidth!==w) throw Error('invalid image')
  return i
}
function point(t,x,y){
  const [a,b,d]=t.c.map(p=>map.latLngToLayerPoint(p))
  return a.add(b.subtract(a).multiplyBy(x)).add(d.subtract(a).multiplyBy(y))
}
async function test(){
  if(innerWidth!==W||innerHeight!==H)throw Error('viewport mismatch')
  const report={config,ua:navigator.userAgent,rectangles:{},states:[],timing:[],inspect:{}}
  for(const [n,v] of Object.entries(spec)){
    const high=await load(n,2400)
    v.fixed=PBX(high)
    report.rectangles[n]={fixed:v.fixed,low:PBX(await load(n,200)),frame:v.frame}
    // Follow-up after inspecting controls on 69. Limit the exception to this scan.
    v.reviewed={...v.frame}
    if(n==='69'){
      v.reviewed.w-=v.fixed.x-v.frame.x
      v.reviewed.x=v.fixed.x
    }
    report.rectangles[n].reviewed=v.reviewed
    high.src=''
  }
  const order=sequence%2?[18,15,18]:[15,18,15]
  map.setView(center,order[0])
  const layer=new SCV(['63','73'].map(n=>({u:n+'-file/2400,/default.jpg',c:spec[n].anchors,k:spec[n].mask})),{pane:'old'}).addTo(map)
  layer._S.forEach((t,i)=>t.n=['63','73'][i])
  for(let j=0;j<3;j++){
    const z=order[j]
    if(j) map.setView(center,z,{animate:false})
    const start=performance.now()
    while(layer._S.some(t=>t.pend||!t.img)){
      if(performance.now()-start>20000||layer._S.some(t=>t.fails))throw Error('loader')
      await wait(40)
    }
    await wait(100)
    const cv=layer._cv, mn=layer._mn, rows=[]
    for(const [idx,u,v] of [[0,.15,.018],[0,.05770833333333336,.028221512247071368],[1,.028,.202]]){
      const t=layer._S[idx], p=point(t,u,v).subtract(mn).multiplyBy(r).floor()
      if(p.x<0||p.x>=cv.width||p.y<0||p.y>=cv.height)continue
      const live=cv.getContext('2d').getImageData(p.x,p.y,1,1).data
      const row={n:t.n,u,v,x:p.x,y:p.y,live:[...live],sample:{}}
      for(const mode of modes){
        const origin=mn.add(L.point(p.x-48,p.y-48).divideBy(r))
        const ctx=paint(layer._S,mode,origin,96,96)
        row.sample[mode]=[...ctx.getImageData(48,48,1,1).data]
      }
      rows.push(row)
    }
    report.states.push({z,rows,loaded:layer._S.map(t=>[t.n,t.img.naturalWidth,t.img.naturalHeight,t.pb])})
    if(j===1){
      // Rotate draw order. Include a synchronous readback in each timed batch.
      const origin=map.latLngToLayerPoint(center).subtract(L.point(160,100))
      for(let k=0;k<6;k++)for(let i=0;i<5;i++){
        const mode=modes[(k+i)%5]
        const t0=performance.now()
        for(let rep=0;rep<8;rep++)paint(layer._S,mode,origin,320*r,200*r).getImageData(160*r,100*r,1,1)
        if(k)report.timing.push([mode,z,performance.now()-t0])
      }
    }
  }
  map.removeLayer(layer)
  // Inspect detail at high zoom, centered locally without refitting anchors.
  if(sequence===2){
    map.setView(center,19,{animate:false})
    const get=async n=>({n,c:spec[n].anchors.map(a=>L.latLng(a)),k:spec[n].mask,
        img:await load(n,2400),pb:report.rectangles[n].low})
    const a=await get('63'), b=await get('73')
    async function detail(id,items,u,v){
      const origin=point(items[0],u,v).round().subtract(L.point(132,88))
      report.inspect[id]={origin,items:items.map(t=>t.n)}
      for(const mode of modes){
        paint(items,mode,origin,528,352)
        await save(id+'-'+mode,canvas)
      }
    }
    await detail('may',[b],.025,.19)
    await detail('street',[a],.15,.018)
    await detail('clark',[a,b],.0577,.02822)
    await detail('clark14',[a,b],.0573,.5)
    const small=await load('73',900)
    paint([{...b,img:small}],'reviewed',report.inspect.may.origin,528,352)
    await save('may-soft',canvas)
    small.src=''
    // Alternate control initialized from 900 px instead of 200.
    for(const t of [a,b]) t.pb=PBX(await load(t.n,900))
    for(const [id,t] of [['may',b],['street',a]]){
      paint([t],'control',report.inspect[id].origin,528,352)
      await save(id+'-other',canvas)
    }
    for(const [n,id,u,v] of [['69','join',.15,.018],['64n','gordon',.968,.168],['79','north',.35,.12]]){
      const t=await get(n), main=n==='79'?b:a
      main.pb=report.rectangles[main.n].low
      await detail(id,[main,t],u,v)
      const origin=report.inspect[id].origin
      for(const [name,one] of [['left',main],['right',t]]){
        paint([one],'frame',origin,528,352);await save(id+'-'+name,canvas)
      }
      // Separate source evidence for static clipping, never a deployable mode.
      if(n==='64n'){
        for(const [side,obj] of [['first',main],['second',t]]){
          paint([{...obj,k:null}],'frame',origin,528,352)
          await save(id+'-'+side,canvas)
        }
      }
      if(n==='69'){
        paint([t],'reviewed',origin,528,352)
        await save('join-second',canvas)
      }
      t.img.src=''
    }
  }
  map.remove()
  await send('seq'+sequence+'.json',JSON.stringify(report))
  parent.postMessage('done',location.origin)
}
test().catch(async e=>{await send('error',String(e)+' '+e.stack)})
