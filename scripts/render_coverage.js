/* Draw controlled comparisons with the viewer's own SCV. No map tiles or exports. */
const pause = ms => new Promise(resolve => setTimeout(resolve, ms))
const sourceKey = image => image ? new URL(image.src).pathname.split('/').slice(2).join('/') : null

function inkLike(r, g, b) {
  return (r + g + b) / 3 < 105 || Math.max(r, g, b) - Math.min(r, g, b) >= 44
}

function pixelCoverage(reference, current, isolated, priorIsolated) {
  const count = {covered: 0, fullyOpaque: 0, removed: 0, reducedOpacity: 0, minimumCoveredAlpha: null,
    added: 0, overlap: 0, coincidentInkProxy: 0,
    removedInkProxy: 0, removedPaperProxy: 0, removedUnclassified: 0,
    ownerInkRemoved: 0, ownerInkRemovedWithOtherCoverage: 0, ownerInkRemovedWithOtherInkProxy: 0}
  const alpha = new Uint8Array(current.length / 4)
  for (let i = 0; i < current.length; i += 4) {
    const visible = current[i + 3] > 0, was = reference[i + 3] > 0
    alpha[i / 4] = current[i + 3]
    if (visible) {
      count.covered++
      count.minimumCoveredAlpha = Math.min(count.minimumCoveredAlpha ?? 255, current[i + 3])
      if (current[i + 3] < reference[i + 3]) count.reducedOpacity++
    }
    if (current[i + 3] === 255) count.fullyOpaque++
    if (visible && !was) count.added++
    if (was && !visible) {
      count.removed++
      const r = reference[i], g = reference[i + 1], b = reference[i + 2]
      if (inkLike(r, g, b)) count.removedInkProxy++
      else if (Math.min(r,g,b) >= 112 && Math.max(r,g,b)-Math.min(r,g,b) <= 37) count.removedPaperProxy++
      else count.removedUnclassified++
    }
    let seen = 0, ink = 0
    for (const layer of isolated) {
      if (!layer[i + 3]) continue
      seen++
      if (inkLike(layer[i], layer[i + 1], layer[i + 2])) ink++
    }
    if (seen >= 2) count.overlap++
    if (ink >= 2) count.coincidentInkProxy++
    for (let j = 0; j < isolated.length; j++) {
      const before = priorIsolated[j], after = isolated[j]
      if (!before[i + 3] || after[i + 3] || !inkLike(before[i], before[i + 1], before[i + 2])) continue
      count.ownerInkRemoved++
      if (seen) count.ownerInkRemovedWithOtherCoverage++
      if (ink) count.ownerInkRemovedWithOtherInkProxy++
    }
  }
  return {alpha, count}
}

function projected(anchors, uv, ratio) {
  return ['x', 'y'].map(k => ratio * (anchors[0][k] + uv[0] * (anchors[1][k] - anchors[0][k]) +
                                                        uv[1] * (anchors[2][k] - anchors[0][k])))
}

function featureSample(canvas, feature, layer, frame) {
  const uv = feature.geometry.coordinates
  const {ratio, viewport} = frame
  const xy = p => projected(layer.rounded, p, ratio)
  const clamp = (a, lo, hi) => Math.max(lo, Math.min(a, hi))
  const ctx = canvas.getContext('2d', {willReadFrequently: true})
  if (feature.geometry.type === 'Point') {
    const pixel = xy(uv).map(Math.floor)
    const [x, y] = pixel
    const inside = x >= viewport[0] && y >= viewport[1] && x < viewport[2] && y < viewport[3]
    const continuous = projected(layer.continuous, uv, ratio)
    return {pixel, alpha: inside ? ctx.getImageData(x, y, 1, 1).data[3] : null,
      roundedMinusContinuousCss: xy(uv).map((v, i) => (v - continuous[i]) / ratio),
      status: inside ? 'sampled' : 'outside viewport'}
  }
  // The May proxy is an axis-aligned rectangle in source UV, rotated by SCV.
  const ring = uv[0]
  const vertices = ring.map(xy)
  const [x0, y0] = [0, 1].map(i => clamp(Math.floor(Math.min(...vertices.map(p => p[i]))), viewport[i], viewport[i+2]))
  const [x1, y1] = [0, 1].map(i => clamp(Math.ceil(Math.max(...vertices.map(p => p[i]))), viewport[i], viewport[i+2]))
  if (x1 <= x0 || y1 <= y0) return {tested: 0, covered: 0, status: 'outside viewport'}
  const whollyInView = vertices.every(([x, y]) => x >= viewport[0] && y >= viewport[1] &&
                                                       x < viewport[2] && y < viewport[3])
  const [a, b, d] = [xy([0,0]), xy([1,0]), xy([0,1])]
  const ux = b[0]-a[0], uy = b[1]-a[1], vx = d[0]-a[0], vy = d[1]-a[1]
  const det = ux * vy - uy * vx
  const minU = Math.min(...ring.map(p => p[0])), maxU = Math.max(...ring.map(p => p[0]))
  const minV = Math.min(...ring.map(p => p[1])), maxV = Math.max(...ring.map(p => p[1]))
  const pixels = ctx.getImageData(x0, y0, x1-x0, y1-y0).data
  let tested = 0, covered = 0, opaque = 0
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const dx = x + .5 - a[0], dy = y + .5 - a[1]
    const u = (dx * vy - dy * vx) / det, v = (ux * dy - uy * dx) / det
    if (u < minU || u > maxU || v < minV || v > maxV) continue
    tested++
    const alpha = pixels[4 * ((y-y0)*(x1-x0) + x-x0) + 3]
    if (alpha) covered++
    if (alpha === 255) opaque++
  }
  return {tested, covered, opaque, status: whollyInView ? 'proxy sampled' : 'in-viewport proxy portion only'}
}

async function post(name, data) {
  const response = await fetch(name, {method: 'POST', body: data})
  if (!response.ok) throw Error('Output rejected: ' + name)
}

function localRegion(scv, width, height, hardCenter) {
  const ratio = scv._r, rect = scv._cv.getBoundingClientRect()
  const viewport = [Math.round(-rect.x*ratio), Math.round(-rect.y*ratio),
                    Math.round((width-rect.x)*ratio), Math.round((height-rect.y)*ratio)]
  const w = Math.min(width, 360)*ratio, h = Math.min(height, 200)*ratio
  const midpoint = hardCenter || [viewport[0]+width*ratio/2, viewport[1]+height*ratio/2]
  const x = Math.max(viewport[0], Math.min(viewport[2]-w, Math.floor(midpoint[0]-w/2)))
  const y = Math.max(viewport[1], Math.min(viewport[3]-h, Math.floor(midpoint[1]-h/2)))
  return {ratio, viewport, roi:[x, y, w, h]}
}

async function verify() {
  const {sequence, layers, config, center} = CASE
  const [width, height, dpr, zooms] = config
  if (innerWidth !== width || innerHeight !== height || devicePixelRatio !== dpr) throw Error('Viewport mismatch')
  const names = Object.keys(layers)
  const map = L.map('map', {zoomControl:false, attributionControl:false, zoomAnimation:false})
  map.createPane('old')
  map.setView(center, zooms[0])
  const scv = new SCV(names.map(n=>({u:n+'/2400,/0/default.jpg',c:layers[n].a,k:layers[n].k})),
                      {pane:'old'}).addTo(map)
  const scratch = document.createElement('canvas')
  scratch.getContext('2d', {willReadFrequently: true})
  scv._cv.getContext('2d')
  const first = {}, within = new Map()
  const modeNames = [...Object.keys(CASE.variants), 'ordinary']
  for (let step=0; step<3; step++) {
    const start = performance.now(), z = zooms[step]
    if (step) map.setView(center, z, {animate:false})
    // A culled layer has want=0 and no image. It has no pixel evidence in this viewport.
    while (scv._S.some(t=>t.want && (t.pend || !t.img))) {
      if (performance.now()-start > 20000 || scv._S.some(t=>t.fails)) throw Error('Incomplete image load '+sequence+'-'+step)
      await pause(30)
    }
    await pause(100)
    if (!scv._S.some(t=>t.img)) throw Error('No visible local image')
    const metadata = {}
    scv._S.forEach((t, i)=>{
      const n=names[i], response=sourceKey(t.img)
      if (!first[n] && response) first[n] = {response, zoom:z, dimensions:[t.img.naturalWidth,t.img.naturalHeight]}
      metadata[n] = {response, dimensions:t.img ? [t.img.naturalWidth,t.img.naturalHeight] : null,
        first:first[n] || null, retained: t.pb === undefined ? 'uninitialized' : t.pb,
        fresh: t.img ? window.PBX(t.img) : null, failures:t.fails||0,
        rounded:t.c.map(p=>map.latLngToLayerPoint(p).subtract(scv._mn)),
        continuous:t.c.map(p=>map.project(p).subtract(map.getPixelOrigin()).subtract(scv._mn))}
    })
    const edgeName = CASE.case === '63-73' ?
      (z === 15 ? 'may' : 'thirteenth') : (CASE.case === '49-67' ? 'seam' : (CASE.window || 'margin'))
    const focus = CASE.case === '63-73' ? (z === 15 ? ['73',[.028,.202]] : ['63',[.15,.018]]) : null
    const frame = localRegion(scv,width,height,focus ? projected(metadata[focus[0]].rounded,focus[1],scv._r) : null)
    const opts = {...frame, width, height, dpr, zoom:z, zooms, origin:map.getPixelOrigin(),
      offset:scv._mn, seconds:(performance.now()-start)/1000}
    const [rx,ry,rw,rh] = frame.roi
    scratch.width=scv._cv.width; scratch.height=scv._cv.height
    const scratchCtx=scratch.getContext('2d')
    const draw = entries => {
      SCV.prototype._draw.call({_m:map,_cv:scratch,_r:scv._r,_S:entries,_mn:scv._mn})
      return scratch
    }
    const shouldCapture = step===1 && ((CASE.case==='63-73' && ((edgeName==='may' && sequence===3) ||
                                (edgeName==='thirteenth' && sequence===0))) || (sequence===2 && z===20))
    const west = shouldCapture && CASE.west_center ? localRegion(scv,width,height,
      Object.values(map.latLngToLayerPoint(CASE.west_center).subtract(scv._mn)).map(v=>v*frame.ratio)) : null
    const makeBoard = () => {
      const board=document.createElement('canvas'), bw=300, bh=Math.round(bw*rh/rw)
      board.width=bw*modeNames.length;board.height=(bh+18)*(names.length+1)
      return {board,bw,bh}
    }
    const primaryBoard=shouldCapture ? makeBoard() : null, westBoard=west ? makeBoard() : null
    const panel = (display, region, canvas, col, row, title) => {
      if(!display)return
      const {board,bw,bh}=display
      if(!board)return
      const ctx=board.getContext('2d'), x=col*bw, y=row*(bh+18)
      ctx.fillStyle='#c6d7e3';ctx.fillRect(x,y,bw,bh+18)
      ctx.drawImage(canvas,...region,x,y,bw,bh)
      ctx.fillStyle='#121820';ctx.font='12px sans-serif';ctx.fillText(title,x+5,y+bh+13)
    }
    let baseline, baselineLayers, westBaseline, westBaselineLayers
    const results={}, westResults={}
    for (const [col, mode] of modeNames.entries()) {
      const entries=scv._S.map((t,i)=>({...t,...(CASE.variants[mode] || {})[names[i]]}))
      const combined=mode==='ordinary' ? scv._cv : draw(entries)
      const pixels=combined.getContext('2d').getImageData(rx,ry,rw,rh).data
      const westPixels=west ? combined.getContext('2d').getImageData(...west.roi).data : null
      panel(primaryBoard,frame.roi,combined,col,0,mode+' combined')
      if(west)panel(westBoard,west.roi,combined,col,0,mode+' combined')
      const sample = (canvas,f) => metadata[f.owner].response ? featureSample(canvas,f,metadata[f.owner],frame)
                                                             : {status:'owner image outside draw'}
      const probes=CASE.features.map(f=>({combined:sample(combined,f)}))
      const isolated=[], westIsolated=[]
      entries.forEach((t,i)=>{
        draw([t])
        panel(primaryBoard,frame.roi,scratch,col,i+1,names[i]+' isolated')
        if(west){
          panel(westBoard,west.roi,scratch,col,i+1,names[i]+' isolated')
          westIsolated.push(scratchCtx.getImageData(...west.roi).data)
        }
        isolated.push(scratchCtx.getImageData(rx,ry,rw,rh).data)
        CASE.features.forEach((f,j)=>{if(f.owner===names[i])probes[j].isolated=sample(scratch,f)})
      })
      if(!baseline){baseline=pixels;baselineLayers=isolated}
      if(west){
        if(!westBaseline){westBaseline=westPixels;westBaselineLayers=westIsolated}
        westResults[mode]=pixelCoverage(westBaseline,westPixels,westIsolated,westBaselineLayers).count
      }
      const {count,alpha}=pixelCoverage(baseline,pixels,isolated,baselineLayers)
      const digest=JSON.stringify([opts.roi,opts.offset,Object.values(metadata).map(m=>[m.response,m.dimensions,m.rounded])])
      const key=Math.floor(sequence/2)+'/'+z+'/'+mode
      const across=parent.historyDiff(key,{digest,bits:alpha,id:sequence+'-'+step},sequence%2)
      const before=within.get(key)
      let roundTrip=null
      if(before && before.digest===digest){
        roundTrip=0
        for(let i=0;i<alpha.length;i++)if(Boolean(before.bits[i])!==Boolean(alpha[i]))roundTrip++
      } else if(!before) within.set(key,{digest,bits:alpha})
      results[mode]={...count,oppositeStart:across,roundTripAlphaXor:roundTrip,probes}
    }
    if(primaryBoard)await post('edge-'+edgeName+'.png',
      await new Promise(resolve=>primaryBoard.board.toBlob(resolve,'image/png')))
    if(westBoard)await post('edge-west.png',await new Promise(resolve=>westBoard.board.toBlob(resolve,'image/png')))
    await post('state-'+sequence+'-'+step+'.json',JSON.stringify({...opts, ua:navigator.userAgent,
      leaflet:L.version, images:metadata, variants:results,
      west:west ? {roi:west.roi,variants:westResults} : null}))
  }
  map.remove()
  parent.postMessage('done',location.origin)
}

if (typeof module === 'object') module.exports = {pixelCoverage, projected}
else verify().catch(async e=>{await post('error',String(e));parent.postMessage('stop',location.origin)})
