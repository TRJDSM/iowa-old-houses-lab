// Execute the viewer's own functions with synthetic inputs and a recording canvas.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict')
const html = fs.readFileSync('review.html', 'utf8')
const src = html.slice(html.indexOf('const LOC='), html.indexOf('window.SHEETS_='))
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

// Drive the actual _up, queue and _drop path with a hand-operated clock and image loader.
let timers = [], sent = []
env.setTimeout = (f, ms) => { const t = {f, ms}; timers.push(t); return t }
env.clearTimeout = t => { timers = timers.filter(x => x !== t) }
Object.assign(env.L, {
  DomUtil: {setPosition() {}},
  latLngBounds: () => ({intersects: () => true})
})
env.Image = class { set src(u) { this.u = u; if (u) sent.push(this) } get src() { return this.u } }
canvas.style = {}
const size = {x:800, y:600, add() {return this}, multiplyBy() {return this}, divideBy() {return this}, round() {return this}}
let span
const syntheticMap = {
  ...map, getSize: () => size, getZoom: () => 17,
  containerPointToLayerPoint: () => ({x:0, y:0}),
  containerPointToLatLng: p => p,
  latLngToContainerPoint: p => ({distanceTo: () => p.d ?? span})
}
const page = (u, d=0) => ({c:[[0,0],[960,0],[0,480]], fr:1, u:u+'/2400,/0/default.jpg', bb:{getCenter:()=>({d})}})
const make = S => Object.assign(Object.create(layer), {_cv:canvas, _m:syntheticMap, _S:S})
const width = im => +im.src.match(/\/(\d+),\//)[1]
function arrive(im) { const w=width(im); Object.assign(im, {naturalWidth:w, naturalHeight:w/2}); im.onload() }
function fire(t) { timers = timers.filter(x => x !== t); t.f() }

// The paper edge is measured once, on the first picture, and kept when a sharper one replaces it.
function loadSequence(widths) {
  const t = page('synthetic'), scv = make([t])
  for (const w of widths) {
    span = w / 1.25; sent = []
    scv._up()
    if (t.img && t.img.naturalWidth >= w) { assert.equal(sent.length, 0); continue } // a sharper picture is kept
    assert.equal(sent[0].src, 'synthetic/' + w + ',/0/default.jpg')
    // PBX accepts a 14/240 trim but resets 15/240 because it exceeds 6%.
    setThumbnailBorder(w === 300 ? 14 : 15)
    calls.length = 0
    arrive(sent[0])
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
assert.equal(timers.length, 0)

// Never more than six requests at once, nearest the map center first, and only standard sizes.
span = 800; sent = []
const many = Array.from({length:20}, (_,i) => page('p'+i, 20-i)), crowd = make(many)
crowd._up()
assert.deepEqual(sent.map(im=>im.src.split('/')[0]), ['p19','p18','p17','p16','p15','p14'])
assert.ok(sent.every(im => [300,600,1200,2400].includes(width(im))))
crowd._up(); assert.equal(sent.length, 6) // moving the map does not ask twice
// After one refusal only three run at once.
sent[0].onerror(); sent[1].onerror(); sent[2].onerror(); assert.equal(sent.length, 6)
sent[3].onerror(); assert.equal(sent.length, 7)
// Requests with no answer after 8 seconds stop holding up the rest, but never more than four of them.
many.forEach(t => { t.fails = 9 })
for (let i=0; i<12; i++) { const t = timers.find(x => x.ms === 8000); if (t) fire(t) }
assert.equal(sent.length, 11)
many.forEach(t => crowd._drop(t))
assert.equal(timers.length, 0)

// A refusal moves on to another standard size, and a blank page is retried without limit.
sent = []; const stuck = page('stuck'), one = make([stuck]); one._up()
const tried = []
for (let i=0; i<200; i++) {
  tried.push(width(sent.at(-1))); sent.at(-1).onerror()
  assert.equal(timers.length, 1); assert.ok(timers[0].ms <= 37500)
  fire(timers[0])
}
assert.deepEqual(tried.slice(0,4), [1200,2400,600,300])
// A request that never answers is given up after 45 seconds, then asked again.
const hung = sent.at(-1), n = sent.length
assert.deepEqual(timers.map(t=>t.ms), [45000,8000]); fire(timers[0]); assert.equal(hung.src, ''); fire(timers[0]); assert.equal(sent.length, n+1)
// Any size fills the page. The sharper picture then replaces it.
while (width(sent.at(-1)) !== 300) { sent.at(-1).onerror(); fire(timers[0]) }
arrive(sent.at(-1)); assert.equal(stuck.img.naturalWidth, 300)
fire(timers[0]); assert.equal(width(sent.at(-1)), 1200); arrive(sent.at(-1))
assert.equal(stuck.img.naturalWidth, 1200); assert.equal(timers.length, 0)
// Two pieces of one page share a single request.
sent = []; const twins = [page('same'), page('same')]; make(twins)._up()
assert.equal(sent.length, 1); arrive(sent[0]); assert.ok(twins.every(t=>t.img===sent[0]))
// On the first pass a blank page gives each size 8 seconds, then tries the next without counting it as a refusal.
{ const t = page('late'), scv = make([t]); sent = []; scv._up()
  for (const w of [2400,600,300]) { const old = sent.at(-1); fire(timers.find(x=>x.ms===8000)); assert.equal(old.src, ''); fire(timers[0]); assert.equal(width(sent.at(-1)), w) }
  fire(timers.find(x=>x.ms===8000)); assert.notEqual(sent.at(-1).src, '') // the last size gets the full 45 seconds
  scv._drop(t); assert.equal(timers.length, 0) }
console.log('Page loader queue, retry, timeout and drop checks passed')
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
