// Execute the viewer's own functions with synthetic inputs and a recording canvas.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict')
const html = fs.readFileSync('review.html', 'utf8')
const src = html.slice(html.indexOf('const SCV='), html.indexOf('window.SHEETS_='))
const calls = []
const ctx = {}
for (const name of ['clearRect','setTransform','save','beginPath','moveTo','lineTo',
                    'closePath','clip','rect','drawImage','restore']) {
  ctx[name] = (...args) => calls.push([name, ...args])
}
const canvas = {getContext: () => ctx}
const env = {L:{Layer:{extend:x=>x}}, window:{}, document:{createElement:()=>canvas}}
const layer = vm.runInNewContext(src + '\nSCV', env)
const img = {naturalWidth:400, naturalHeight:200}
function setThumbnailBorder(n) {
  ctx.getImageData = (x,y,w,h) => {
    const data = new Uint8Array(w*h*4).fill(255)
    for (let j=0;j<h;j++) data.fill(0,j*w*4,(j*w+n)*4)
    return {data}
  }
}
function borders(n) {
  setThumbnailBorder(n)
  return env.window.PBX(img)
}
assert.equal(borders(0), null)
assert.equal(borders(16), null) // over 6%
const pb = borders(6)
assert.equal(pb.x, .025)
calls.length = 0
const map = {latLngToLayerPoint: ([x,y]) => ({subtract: m => ({x:x-m.x,y:y-m.y})})}
layer._draw.call({_m:map, _mn:{x:10,y:20}, _cv:canvas, _r:2,
  _S:[{c:[[110,120],[130,320],[-190,100]], img, pb, k:[[0,0],[.95,0],[0,1]]}]})
assert.deepEqual(calls.filter(c=>c[0]==='setTransform')[1], ['setTransform',.1,1,-3,-.2,200,200])
assert.deepEqual(calls.find(c=>c[0]==='lineTo'), ['lineTo',380,0])
assert.deepEqual(calls.find(c=>c[0]==='rect'), ['rect',10,0,390,200])
assert.equal(calls.filter(c=>c[0]==='clip').length,2)
assert.equal(calls.filter(c=>c[0]==='drawImage').length,1)
assert.equal(ctx.globalCompositeOperation,'source-over')
console.log('SCV draw matrix, mask and PBX synthetic checks passed')

// Drive the actual _up/onload/_drop path. Inject a one-column difference
// between two synthetic PBX thumbnails, without simulating browser resampling.
Object.assign(env.L, {
  DomUtil: {setPosition() {}},
  latLngBounds: () => ({intersects: () => true})
})
env.Image = class {}
canvas.style = {}
const size = {x:800, y:600, add() {return this}, multiplyBy() {return this}, round() {return this}}
let span
const syntheticMap = {
  ...map, getSize: () => size, getZoom: () => 17,
  containerPointToLayerPoint: () => ({x:0, y:0}),
  containerPointToLatLng: p => p,
  latLngToContainerPoint: () => ({distanceTo: () => span})
}
function loadSequence(widths) {
  const t = {c:[[0,0],[960,0],[0,480]], fr:1, u:'synthetic/2400,/0/default.jpg'}
  const scv = Object.assign(Object.create(layer), {_cv:canvas, _m:syntheticMap, _S:[t]})
  for (const width of widths) {
    span = width / 1.25
    scv._up()
    assert.equal(t.pend.src, 'synthetic/' + width + ',/0/default.jpg')
    // PBX accepts a 14/240 trim but resets 15/240 because it exceeds 6%.
    setThumbnailBorder(width === 300 ? 14 : 15)
    calls.length = 0
    Object.assign(t.pend, {naturalWidth:width, naturalHeight:width/2})
    t.pend.onload()
  }
  assert.equal(t.img.naturalWidth, 1200)
  const clip = calls.find(c=>c[0]==='rect')
  const left = clip ? clip[1] : 0
  scv._drop(t)
  assert.equal(t.pb?.x ?? 0, left/1200)
  return left
}
assert.equal(loadSequence([300,1200]), 70)
assert.equal(loadSequence([1200,300,1200]), 0)
assert.equal(loadSequence([1200]), 0)
console.log('Synthetic first-load PBX test passed: final left clip 70 vs 0 of 1200 pixels')

// Coverage metrics use actual RGBA samples from equivalent draw variants.
const {pixelCoverage, projected} = require('../scripts/render_coverage.js')
const white=[245,243,237,255], clear=[0,0,0,0], ink=[32,26,19,255], color=[228,177,69,255]
const rgba=(...pixels)=>Uint8ClampedArray.from(pixels.flat())
const reference=rgba(white,ink,color,ink,clear)
const current=rgba(clear,clear,color,ink,white)
const priorA=rgba(white,ink,color,ink,clear), priorB=rgba(clear,clear,color,ink,white)
const afterA=rgba(clear,clear,clear,ink,clear), afterB=priorB
const metrics=pixelCoverage(reference,current,[afterA,afterB],[priorA,priorB])
assert.deepEqual([...metrics.alpha],[0,0,255,255,255])
assert.equal(metrics.count.removed,2)
assert.equal(metrics.count.removedPaperProxy,1)
assert.equal(metrics.count.removedInkProxy,1)
assert.equal(metrics.count.overlap,1)
assert.equal(metrics.count.coincidentInkProxy,1)
assert.equal(metrics.count.ownerInkRemoved,2)
assert.equal(metrics.count.ownerInkRemovedWithOtherInkProxy,1)
const edge=pixelCoverage(rgba(ink,white),rgba([32,26,19,192],white),[],[])
assert.equal(edge.count.removed,0)
assert.equal(edge.count.reducedOpacity,1)
assert.equal(edge.count.minimumCoveredAlpha,192)
assert.deepEqual(projected([{x:30,y:40},{x:30,y:140},{x:-70,y:40}], [.1,.2], 2), [20,100])
calls.length=0
layer._draw.call({_m:map,_mn:{x:0,y:0},_cv:canvas,_r:2,
  _S:[{c:[[0,0],[100,0],[0,50]],img,pb:null,k:[[0,0],[.5,0],[.5,1],[0,1]]},
      {c:[[0,0],[100,0],[0,50]],img,pb:null,k:[[.5,0],[1,0],[1,1],[.5,1]]}]})
assert.equal(calls.filter(c=>c[0]==='clip').length,2)
assert.equal(calls.filter(c=>c[0]==='rect').length,0)
assert.deepEqual(calls.filter(c=>c[0]==='moveTo'), [['moveTo',0,0],['moveTo',200,0]])
console.log('Rendered coverage regressions passed: vulnerable ink, blank loss, overlap and exact seam clips')
