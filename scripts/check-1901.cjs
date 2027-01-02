// Run from the lab root with Node. Fail closed on viewer drift or a partial batch.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const git = (...args) => execFileSync('git',args,{encoding:'utf8',maxBuffer:4000000}).trimEnd();
const read = path => fs.readFileSync(path,'utf8');
const hash = path => git('hash-object',path);
const base = JSON.parse(read('data/baseline-1901.json'));
const tracker = JSON.parse(read('data/placement-tracker.json'));
// The January 1, 2027 loader asks the Library of Congress for a few pages at a time. Reverse that one exact change, then check everything else as before.
const loader = JSON.parse(read('data/controls/viewer-loader-20270101.json')).pairs;
const html = loader.reduce((h,{before,after}) => { assert.equal(h.split(after).length,2,'Missing or duplicate loader fragment'); return h.replace(after,()=>before); }, read('review.html'));
const original = git('cat-file','blob','58cfeb143202d66490f76fd8eb73de362c788212');
assert.equal(hash('data/baseline-1901.json'),'e3ab3f1b4d10001ce6d1b51fd3c7ef442d6b23f6');
assert.equal(tracker.baselineCommit,base.source.commit);
assert.equal(tracker.reviewBlob,hash('review.html'));
function withoutIndex1901(viewer) {
  const edits = [
  [
    "const LY={",
    "const indexBounds=L.latLngBounds([[41.54856209071374,-93.67405213307705],[41.6382442337884,-93.54481234566474]]);\nconst key1901=L.imageOverlay(\"data/key1901/index1901.webp\",indexBounds,{pane:\"old\",interactive:false,attribution:'1901 index · approximate · <a href=\"https://www.loc.gov/item/sanborn02629_003/\">LOC I</a> / <a href=\"https://www.loc.gov/item/sanborn02629_004/\">II</a>'});\nconst LY={key1901,"
  ],
  [
    "const NOTE={",
    "const NOTE={key1901:\"Approximate index for both 1901 volumes. Use printed numbers to find sheets. Positions can be off by a block or more.\","
  ],
  [
    "<button data-k=\"s1891\">",
    "<button data-k=\"key1901\">1901 Index · Approx.</button><button data-k=\"s1891\">"
  ],
  [
    "nt.textContent=NOTE[k];",
    "nt.textContent=NOTE[k];if(k===\"key1901\"&&(!indexBounds.contains(M.getCenter())||M.getZoom()<14))M.setView([41.593,-93.621],14,{animate:false});"
  ],
  [
    "var PRI={rail:6",
    "var PRI={key1901:3,rail:6"
  ]
];
  for (const [before, added] of edits.reverse()) {
    assert.equal(viewer.split(added).length, 2, 'Missing or duplicate 1901 index fragment');
    viewer = viewer.replace(added, () => before);
  }
  return viewer;
}
function without1957(viewer) {
  const changes = [
  [
    "nt.textContent=NOTE[k];if(k===\"s1957\"&&(M.getZoom()<14||!extent1957.contains(M.getCenter())))M.setView([41.5889,-93.62045],16,{animate:false});",
    "nt.textContent=NOTE[k];"
  ],
  [
    "var GOOD=['s1957','s1920'",
    "var GOOD=['s1920'"
  ],
  [
    "s1957:3,s1920:3",
    "s1920:3"
  ],
  [
    "<button data-k=\"s1957\">1957 Sanborn</button><button data-k=\"s1920\">",
    "<button data-k=\"s1920\">"
  ],
  [
    "const NOTE={s1957:\"1957 Des Moines Sanborn • Volumes 1, 1a, 2, 3 and 4. Coverage varies by block.\",",
    "const NOTE={"
  ],
  [
    "// Des Moines 1957. Keep each volume within its own published bounds.\nconst volumes1957=[\n [\n  \"https://tiles.oldinsurancemaps.net/cog/tiles/WebMercatorQuad/{z}/{x}/{y}.png?tilesize=512&url=https%3A%2F%2Fs3.us-central-1.wasabisys.com%2Foldinsurancemaps%2Fuploaded%2Fmosaics%2Fsanborn02629_012-main-content__2025-12-02__s4MiDt.tif\",\n  [\n   -93.70410919189455,\n   41.547002259688625,\n   -93.58222961425781,\n   41.60106694235529\n  ]\n ],\n [\n  \"https://tiles.oldinsurancemaps.net/cog/tiles/WebMercatorQuad/{z}/{x}/{y}.png?tilesize=512&url=https%3A%2F%2Fs3.us-central-1.wasabisys.com%2Foldinsurancemaps%2Fuploaded%2Fmosaics%2Fsanborn02629_013-main-content__2025-12-06__0Pbwu2.tif\",\n  [\n   -93.64179611206053,\n   41.57179287419555,\n   -93.61536026000977,\n   41.601580404022755\n  ]\n ],\n [\n  \"https://tiles.oldinsurancemaps.net/cog/tiles/WebMercatorQuad/{z}/{x}/{y}.png?tilesize=512&url=https%3A%2F%2Fs3.us-central-1.wasabisys.com%2Foldinsurancemaps%2Fuploaded%2Fmosaics%2Fsanborn02629_014-main-content__2025-12-03__SVxp5p.tif\",\n  [\n   -93.61862182617189,\n   41.55214099209551,\n   -93.52523803710938,\n   41.602864040317144\n  ]\n ],\n [\n  \"https://tiles.oldinsurancemaps.net/cog/tiles/WebMercatorQuad/{z}/{x}/{y}.png?tilesize=512&url=https%3A%2F%2Fs3.us-central-1.wasabisys.com%2Foldinsurancemaps%2Fuploaded%2Fmosaics%2Fsanborn02629_015-main-content__2025-12-03__SDIknY.tif\",\n  [\n   -93.70410919189455,\n   41.59952653283976,\n   -93.61209869384766,\n   41.63096927195612\n  ]\n ],\n [\n  \"https://tiles.oldinsurancemaps.net/cog/tiles/WebMercatorQuad/{z}/{x}/{y}.png?tilesize=512&url=https%3A%2F%2Fs3.us-central-1.wasabisys.com%2Foldinsurancemaps%2Fuploaded%2Fmosaics%2Fsanborn02629_016-main-content__2025-12-03__SLnO5j.tif\",\n  [\n   -93.63956451416016,\n   41.59888468468949,\n   -93.53845596313477,\n   41.64520971221466\n  ]\n ]\n];\nconst san1957=L.layerGroup([], {pane:\"old\", attribution:'1957 <a href=\"https://oldinsurancemaps.net/des-moines-ia\">OldInsuranceMaps contributors</a> · <a href=\"https://www.loc.gov/item/sanborn02629_012/\">LOC Sanborn</a>'});\nconst extent1957=L.latLngBounds([]);\nfor(const [url,[w,s,e,n]] of volumes1957){\n const bounds=L.latLngBounds([[s,w],[n,e]]);\n extent1957.extend(bounds);\n san1957.addLayer(L.tileLayer(url,{pane:\"old\",bounds,noWrap:true,minZoom:10,maxNativeZoom:20,maxZoom:22,updateWhenIdle:true,keepBuffer:1}));\n}\n// The comparison picker assigns the pane to the group before adding it.\nsan1957.onAdd=function(map){\n this.eachLayer(layer=>{layer.options.pane=this.options.pane});\n L.LayerGroup.prototype.onAdd.call(this,map);\n};\nconst LY={s1957:san1957,",
    "const LY={"
  ]
];
  for (const [added, before] of changes) {
    assert.equal(viewer.split(added).length, 2, 'Missing or duplicate 1957 viewer fragment');
    viewer = viewer.replace(added, () => before);
  }
  return viewer;
}
// Reverse only the individually reviewed, exact 1891 additions before the legacy
// structural comparison. Any missing, duplicated or changed fragment fails closed.
function without1891(viewer) {
  const changes = [["'s1891','s1884','rail','glo','road','a1875'","'s1884','rail','glo','road','a1875'"],["s1891:3,s1884:3,a1875:2","s1884:3,a1875:2"],["nt.textContent=NOTE[k];if(k===\"s1891\"&&(M.getZoom()<14||!bounds1891.contains(M.getCenter())))M.setView([41.5889,-93.62045],16,{animate:false});","nt.textContent=NOTE[k];"],["<button data-k=\"s1891\">1891 Sanborn</button><button data-k=\"s1884\">1884 Sanborn</button>","<button data-k=\"s1884\">1884 Sanborn</button>"],["const NOTE={s1891:\"1891 Des Moines Sanborn • OldInsuranceMaps. Partial coverage. Check alignment against lot lines.\",","const NOTE={"],["const LY={s1891:san1891,","const LY={"],["const bounds1891=L.latLngBounds([[41.55406791144,-93.68050575256],[41.63058435152,-93.58325958252]]);\nconst san1891=L.tileLayer(\"https://tiles.oldinsurancemaps.net/cog/tiles/WebMercatorQuad/{z}/{x}/{y}.png?tilesize=512&url=\"+encodeURIComponent(\"https://s3.us-central-1.wasabisys.com/oldinsurancemaps/uploaded/mosaics/sanborn02629_002-main-2023-09-10__8Nnykz.tif\"),{\n pane:\"old\",bounds:bounds1891,noWrap:true,minZoom:10,maxNativeZoom:20,maxZoom:22,updateWhenIdle:true,\n attribution:'1891 <a href=\"https://oldinsurancemaps.net/map/sanborn02629_002\">OldInsuranceMaps</a> (nolancrees, acfc) · <a href=\"https://www.loc.gov/item/sanborn02629_002/\">LOC Sanborn</a>'\n});\nconst LY={","const LY={"]];
  for (const [added, before] of changes) {
    assert.equal(viewer.split(added).length, 2, 'Missing or duplicate 1891 viewer fragment');
    viewer = viewer.replace(added, () => before);
  }
  return viewer;
}
const strip = h => h.trimEnd().replace(/const SHEETS=.*?;/,'').replace(/const REVIEWED1901=.*?;/,'');
// Keep the reviewed Full Map comparison for 63/73 as well as pending sheets.
// Sheets 21, 24, 27 and 28 already showed their approved positions on the lab Full Map, so returning them to review must not move them there.
const fullMapApproved=[21,24,27,28];
const approved54=new Set(JSON.parse(read('data/approved-anchors.json')).approvals.filter(a=>['docs/review-20270101-fifty-four.md','docs/review-20270102-thirty-four.md'].includes(a.approvalRecord)).map(a=>a.key));
const comparison = e=>(e.status==='candidate_pending_review'&&!fullMapApproved.includes(e.sheet))||[63,73,162,165,171,172,176,182,183,228].includes(e.sheet)
  // Corrected sheets approved January 1 and 2, 2027 keep their original position on the Full Map.
  ||(e.status==='approved'&&!fullMapApproved.includes(e.sheet)&&JSON.stringify(e.currentAnchors)!==JSON.stringify(e.originalAnchors)&&approved54.has(e.key))
  ||(e.sheet===71&&e.part==='b')||(e.sheet===213&&['c','d'].includes(e.part))||(e.sheet===65&&["a","c"].includes(e.part));
const rollback = Object.fromEntries(tracker.entries.filter(comparison)
  .sort((a,b)=>a.key.localeCompare(b.key)).map(e=>[e.key,e.originalAnchors]));
const full = 'window.SHEETS_=SHEETS.map(s=>{const a='+JSON.stringify(rollback)+'[s.id+":"+(s.part||"")];return a?{...s,a}:s});const san=new SCV(window.SHEETS_.filter';
const legacy = 'window.SHEETS_=SHEETS;const san=new SCV(SHEETS.filter';
const priorNote = "Approved: 11, 19, 20, 21, 22, 24, 26a and 27. Sheet 28 is a new candidate awaiting visual review. Unchanged 1901 sheets are hidden.";
const unchanged=tracker.unchangedReview;
assert.ok(Array.isArray(unchanged));
assert.equal(new Set(unchanged).size,unchanged.length);
assert.ok(unchanged.every(k=>tracker.entries.some(e=>e.key===k&&e.status==='retained_original')));
const unchangedNames=tracker.entries.filter(e=>unchanged.includes(e.key)).sort((a,b)=>a.sheet-b.sheet||String(a.part||'').localeCompare(String(b.part||''))).map(e=>String(e.sheet)+(e.part||''));
const names = tracker.entries.filter(e=>e.status==='candidate_pending_review')
  .sort((a,b)=>a.sheet-b.sheet).map(e=>String(e.sheet)+(e.part||''));
const insetOnly = !names.length && unchangedNames.length===1 && unchangedNames[0]==='198b';
const currentNote = insetOnly ? tracker.approvedCount+' approved placements. Only the 198b school inset near Washington and E 14th awaits review. The rest of Sheet 198 is separate. Trimming checks remain open. Small Street alignment remains uncertain near Pennsylvania and E 9th on Sheets 182 and 183.' : tracker.approvedCount+' approved placements.'+(names.length
  ? ' '+(names.length===1?'Sheet ':'Sheets ')+new Intl.ListFormat('en').format(names)
    +(names.length===1?' awaits human review. Choose 1901 Full Map to compare its original.':' await human review. Choose 1901 Full Map to compare their originals.')
  : unchanged.length?'':' No pending candidates.')+(unchanged.length?' '+unchanged.length+' provisional unchanged placements await human review: '+new Intl.ListFormat('en').format(unchangedNames)+'. No coordinate changes; preliminary review is not certification.':'')+" Small Street alignment remains uncertain near Pennsylvania and E 9th on Sheets 182 and 183.";
assert.ok(html.includes(full) && html.includes(currentNote));
// Pin the reviewed search block separately and still verify every other viewer byte.
const search = h => h.slice(h.indexOf('var RX='),h.indexOf("M.on('click',function(ev){var b=document.querySelector('button[data-k="));
assert.equal(require('node:crypto').createHash('sha256').update(search(html)).digest('hex'),'a1a68dcc134d8be1f29d6bd49927005277b28135e90dc75a15de557180ca4e40');
// One independently pinned composition. Never change the renderer for any other sheet.
const margin=html.slice(html.indexOf('// Separate margin exception'),html.indexOf('const SHEETS84='));
assert.equal(require('node:crypto').createHash('sha256').update(margin).digest('hex'),'b2378a0ab2bf197c4c9e7ed04e07629868c387cfc8517c1fc645da51895a36f9');
assert.deepEqual(JSON.parse(html.match(/const margin47=(.*?);/)[1]),JSON.parse(read('data/controls/65-47-display.json')).masks);
// Validate the independently recorded south masks and reverse only their exact viewer fragment.
const southMasks = JSON.parse(read('data/controls/revised-south-edge-masks.json'));
const southMaskLine = 'const revisedSouthMasks='+JSON.stringify(southMasks)+';\n';
const approvedSouthKeys = ['0020:', '0022:'].map(n=>'g02629190101:02629_01_1901-'+n);
// Approvals returned to pending by an owner-authorized display change. Keep the original record intact.
const reopenedList=JSON.parse(read('data/controls/reopened-approvals-20261231.json')).approvals;
assert.equal(reopenedList.length,79);
// A sheet reopened twice has two records. The oldest is the original approval.
const reopened=new Map([...reopenedList].reverse().map(a=>[a.key,a]));
for(const a of reopenedList){
  const k=a.key;
  const e=tracker.entries.find(x=>x.key===k);
  assert.ok(['retained_original','candidate_pending_review','approved'].includes(e.status));
  // These sheets were also moved after their approval. The run report must hold both the approved and the current position.
  const movedReport={'g02629190101:02629_01_1901-0011:':'docs/runs/20270101-batch-2/11.json','g02629190101:02629_01_1901-0026:a':'docs/runs/20270101-batch-3/26a.json','g02629190102:02629_02_1901-0160:a':'docs/runs/20270101-batch-4/160a.json','g02629190101:02629_01_1901-0049:':'docs/runs/20270101-batch-7/49.json','g02629190102:02629_02_1901-0165:':'docs/runs/20270101-batch-7/165.json','g02629190102:02629_02_1901-0153:':'docs/runs/20270101-batch-8/153.json','g02629190101:02629_01_1901-0013:':'docs/runs/20270102-batch-9/13.json','g02629190102:02629_02_1901-0192:':'docs/runs/20270102-batch-9/192.json'}[k];
  const moved=movedReport&&JSON.parse(read(movedReport));
  // A moved sheet approved again in its new place has a later record at that place.
  if(moved&&a===reopened.get(k)){assert.equal(moved.key,k);assert.deepEqual(moved.before.currentAnchors,a.anchors);assert.deepEqual(moved.anchorAfter,e.currentAnchors);}
  else assert.deepEqual(e.currentAnchors,a.anchors);
  // Sheets 11, 21, 24, 26a, 27 and 28 predate approval files. Their records name the locked viewer blob, which must still exist.
  const blob=['0011:','0021:','0024:','0026:a','0027:','0028:'].some(n=>k==='g02629190101:02629_01_1901-'+n)&&a.approvalRecord.match(/locked in viewer blob ([0-9a-f]{40})$/);
  assert.ok(blob?git('cat-file','-t',blob[1])==='blob':fs.existsSync(a.approvalRecord));
  assert.ok(fs.existsSync(a.report));
  // The earlier record is history. A sheet approved again needs its own newer record.
  const again=JSON.parse(read('data/approved-anchors.json')).approvals.find(x=>x.key===k);
  assert.equal(Boolean(again),e.status==='approved');
  if(again) assert.ok((again.edges||again.pieces)&&again.approvalRecord!==a.approvalRecord);
}
const westKeys = ['0182:', '0183:'].map(n=>'g02629190102:02629_02_1901-'+n);
for (const key of westKeys) {
  const e=tracker.entries.find(e=>e.key===key);
  assert.ok(e.status==='approved'||reopened.has(key));
  const trial=JSON.parse(read('docs/runs/20261231-west-review/'+e.sheet+'.json'));
  assert.equal(trial.key,key);
  assert.deepEqual(e.currentAnchors,trial.anchorAfter);
  assert.deepEqual(southMasks[key],trial.maskAfter);
  assert.deepEqual(base.sheets[tracker.entries.indexOf(e)].k,trial.maskBefore);
}
assert.ok(Object.keys(southMasks).some(k=>approvedSouthKeys.includes(k)));
for (const [key, polygon] of Object.entries(southMasks)) {
  assert.ok(approvedSouthKeys.includes(key)||westKeys.includes(key));
  assert.ok(polygon.length >= 3 && polygon.every(p=>p.length===2 && p.every(n=>Number.isFinite(n)&&n>=0&&n<=1)));
}
const southMaskFragment = 'k:revisedSouthMasks[s.id+":"+(s.part||"")]||s.k';
// Review-only seam cuts include the measured outer paper bounds. Prevent a second variable first-load crop.
const batchFile = 'data/controls/revised-trims-20261231.json';
const batchTrim = JSON.parse(read(batchFile));
assert.equal(hash(batchFile),'25a542670a3d365d44387302af5cf304e63013e7');
assert.equal(Object.keys(batchTrim).length,39);
const batchLine = 'const reviewTrims='+JSON.stringify(batchTrim)+';\n';
const batchUse = 'k:reviewTrims[s.id+":"+(s.part||"")]||revisedSouthMasks[s.id+":"+(s.part||"")]||s.k';
const batchPaper = 'display1901.forEach((s,i)=>{if(reviewTrims[s.id+":"+(s.part||"")])sanReviewed._S[i].pb=null;});\n';
// Display-only edge repairs for sheets awaiting review. An override never moves a sheet: any re-expressed
// anchors must match the recorded current position. Position changes belong in SHEETS with their own report.
const repairFile='data/controls/revised-edge-repairs-20270102a.json';
const repairs=JSON.parse(read(repairFile));
const repairLine='const edgeRepairs='+JSON.stringify(repairs)+';\n';
const repairUse='.map(s=>({...s,...edgeRepairs[s.id+":"+(s.part||"")]}))';
const repairPaper='display1901.forEach((s,i)=>{if(edgeRepairs[s.id+":"+(s.part||"")])sanReviewed._S[i].pb=null;});\n';
// 47 keeps its pinned margin exception. This later line lets an edge repair trim it.
const repair47='// Owner-authorized trim of 47. The pinned margin exception above stays as approved history.\n{const k47="g02629190101:02629_01_1901-0047:",s47=sanReviewed._S.find(t=>t.u.includes("1901-0047/"));if(s47&&edgeRepairs[k47])s47.k=edgeRepairs[k47].k;}\n';
assert.ok(html.indexOf(repair47)>html.indexOf('original47.k=margin47.s47'));
for(const fragment of [repairLine,repairUse,repairPaper,repair47]) assert.equal(html.split(fragment).length,2);
assert.ok(html.includes('const sanReviewed=new SCV(display1901'+repairUse+'.map(s=>({u:'));
assert.ok(html.indexOf(repairPaper)>html.indexOf('const sanReviewed=new SCV('));
assert.equal(Object.keys(repairs).length,130);
// Four display pieces: the trimmed main frame of 65, the 9th to 8th strip of 49, and the two parts of 38 west of 13th. Exact text, tied to the saved control.
const pieces=JSON.parse(read('data/controls/revised-display-pieces-20270101b.json'));
assert.deepEqual(Object.keys(pieces),['main65','west49','mid38','west38']);
const pieceLine='// Owner-authorized display pieces: the trimmed main frame of 65, the strip of 49 between 9th and 8th, and the two parts of 38 west of 13th, each with its own position.\nconst displayPieces='+JSON.stringify(pieces)+';\n{const main65=sanReviewed._S.find(t=>t.u.includes(sheet65Id+"/"));if(linked65&&main65)main65.k=displayPieces.main65.k;for(const [id,name] of [["1901-0049/","west49"],["1901-0038/","mid38"],["1901-0038/","west38"]]){const s=sanReviewed._S.find(t=>t.u.includes(id));if(!s)continue;const q=new SCV([{u:s.u,c:displayPieces[name].a,k:displayPieces[name].k}])._S[0];q.pb=null;sanReviewed._S.push(q);}}\n';
assert.equal(html.split(repair47+pieceLine).length,2);
// Approved pieces are locked by hash.
for(const a of JSON.parse(read('data/approved-anchors.json')).approvals) for(const [n,h] of Object.entries(a.pieces?.sha256||{})) assert.equal(require('node:crypto').createHash('sha256').update(JSON.stringify(pieces[n])).digest('hex'),h,n);
for(const p of Object.values(pieces)) assert.ok(p.k.length>=3&&p.k.every(q=>q.length===2&&q.every(v=>Number.isFinite(v)&&v>=0&&v<=1)));
{
  // A piece may turn and slide, never stretch: Sanborn's own scale on every side, and corners near the rest of its page.
  const merc=([lat,lng])=>[6378137*Math.log(Math.tan(Math.PI/4+lat*Math.PI/360)),6378137*lng*Math.PI/180];
  const d=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
  for(const [name,sheet,far] of [['west49','0049',8],['mid38','0038',14],['west38','0038',27]]){
    const w=pieces[name].a.map(merc), m=tracker.entries.find(e=>e.key==='g02629190101:02629_01_1901-'+sheet+':').currentAnchors.map(merc);
    for(const j of [1,2]) assert.ok(Math.abs(d(w[0],w[j])/d(m[0],m[j])-1)<(sheet==='0049'?1e-4:.012),name);
    assert.ok(w.every((p,j)=>d(p,m[j])<far),name);
  }
  const u=pieces.mid38.a.map(merc), v=pieces.west38.a.map(merc);
  for(const j of [1,2]) assert.ok(Math.abs(d(u[0],u[j])/d(v[0],v[j])-1)<1e-4);
}
const repairFirst='k:(edgeRepairs[s.id+":"+(s.part||"")]||{}).k||reviewTrims[';
assert.equal(html.split(repairFirst).length,2);
for(const [id,r] of Object.entries(repairs)){
  const i=tracker.entries.findIndex(x=>x.key===id), e=tracker.entries[i], b=base.sheets[i];
  // A sheet awaiting review may override saved edges. An approved sheet must match the edges Tyler approved.
  const own=JSON.parse(read('data/approved-anchors.json')).approvals.find(a=>a.key===id);
  assert.ok(e && (e.status==='candidate_pending_review'||unchanged.includes(id)||(e.status==='approved'&&own&&own.edges)));
  if(own) {
    assert.equal(require('node:crypto').createHash('sha256').update(JSON.stringify(r)).digest('hex'),own.edges.sha256);
    assert.deepEqual(JSON.parse(read(own.edges.file))[id],r);
  }
  assert.ok(Object.keys(r).every(k=>['r','a','k'].includes(k)));
  assert.ok(r.k.length>=3&&r.k.every(p=>p.length===2&&p.every(v=>Number.isFinite(v)&&v>=0&&v<=1)));
  assert.equal('r' in r,'a' in r);
  if(!r.a) continue;
  assert.equal(r.r,'full');
  const [x,y,w,h]=b.r.slice(4).split(',').map(v=>Number(v)/100);
  // Compare in the viewer's own Web Mercator plane, in metres, with a 1 mm limit.
  const merc=([lat,lng])=>[6378137*Math.log(Math.tan(Math.PI/4+lat*Math.PI/360)),6378137*lng*Math.PI/180];
  const m=r.a.map(merc), at=(u,v)=>[0,1].map(j=>m[0][j]+u*(m[1][j]-m[0][j])+v*(m[2][j]-m[0][j]));
  [at(x,y),at(x+w,y),at(x,y+h)].forEach((p,n)=>p.forEach((v,j)=>assert.ok(Math.abs(v-merc(e.currentAnchors[n])[j])<1e-3)));
}
// Locked edges cannot be dropped from the viewer without returning the sheet to review.
for(const a of JSON.parse(read('data/approved-anchors.json')).approvals) if(a.edges) assert.ok(a.key in repairs);
const withoutRepairs=html.replace(repairLine,'').replace(repairUse,'').replace(repairPaper,'').replace(repair47,'').replace(pieceLine,'').replace(repairFirst,'k:reviewTrims[');
for(const fragment of [batchLine,batchUse,batchPaper]) assert.equal(withoutRepairs.split(fragment).length,2);
assert.ok(withoutRepairs.split('const sanReviewed=new SCV(')[1].split('\n')[0].includes(batchUse));
assert.ok(html.indexOf(batchPaper)>html.indexOf('const sanReviewed=new SCV('));
for(const [id,points] of Object.entries(batchTrim)){
  const e=tracker.entries.find(x=>x.key===id);
  assert.ok(e && (e.status==='approved'||unchanged.includes(id)||(reopened.has(id)&&id in repairs)));
  assert.ok(!(id in southMasks));
  assert.ok(points.length>=3&&points.every(p=>p.length===2&&p.every(v=>Number.isFinite(v)&&v>=0&&v<=1)));
}
const withoutBatch=withoutRepairs.replace(batchLine,'').replace(batchUse,southMaskFragment).replace(batchPaper,'');
assert.equal(withoutBatch.split(southMaskLine).length,2);
assert.equal(withoutBatch.split(southMaskFragment).length,2);
assert.ok(withoutBatch.split('const sanReviewed=new SCV(')[1].split('\n')[0].includes(southMaskFragment));
const withoutSouthMasks = withoutBatch.replace(southMaskLine,'').replace(southMaskFragment,'k:s.k');
const block65=withoutSouthMasks.slice(withoutSouthMasks.indexOf('// Linked 65a/c'),withoutSouthMasks.indexOf('// Separate margin exception'));
assert.equal(require('node:crypto').createHash('sha256').update(block65).digest('hex'),'b727c6d40dcaddfeec2bc75dfca03d1553018c685379b568aa61a8501ab90076');
const legacyReviewed=original.slice(original.indexOf('window.REVIEWED1901_=REVIEWED1901;'),original.indexOf('const SHEETS84='));
const comparable=without1891(without1957(withoutIndex1901(withoutSouthMasks))).replace(margin,'').replace('\n'+block65,()=>legacyReviewed);
assert.equal(strip(comparable).replace(search(html),()=>search(original)),strip(original).replace(legacy,full).replace(priorNote,currentNote));
const scripts = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)].map(m=>m[1]).filter(s=>s.trim());
assert.ok(scripts.length);
scripts.forEach((s,i)=>new vm.Script(s,{filename:'inline-'+i}));
const array = h => JSON.parse(h.match(/const SHEETS=(.*?);/)[1]);
const sheets = array(html), prior = array(original);
const lockedViewer = array(git('cat-file','blob','7bf06210e198b0c6c93ca94ddfa660a86dc10e0c'));
const lock = JSON.parse(read('data/approved-anchors.json'));
const locked = new Map(lock.approvals.map(a=>[a.key,a]));
assert.equal(locked.size,lock.approvals.length);
const key = s => s.id+':'+(s.part||'');
const frozen = ['0011:','0019:','0020:','0021:','0022:','0024:','0026:a','0027:','0028:','0049:'].map(s=>'g02629190101:02629_01_1901-'+s);
assert.equal(tracker.approvedCount,locked.size);
const ownerBatch=JSON.parse(read('docs/review-20261231-batch.json'));
assert.equal(new Set(ownerBatch.map(e=>e.key)).size,29);
for (const entry of ownerBatch) {
  const approved=reopened.get(entry.key)||locked.get(entry.key);
  assert.ok(approved);
  assert.deepEqual(approved.anchors,entry.anchors);
  assert.equal(approved.report,entry.report);
  assert.equal(approved.approvalRecord,'docs/review-20261231-batch.md');
  if(entry.corrected) {
    const r=JSON.parse(read(approved.report));
    assert.equal(r.key,entry.key);
    assert.deepEqual(r.anchorAfter,approved.anchors);
    assert.deepEqual(r.anchorBefore,tracker.entries.find(e=>e.key===entry.key).originalAnchors);
  }
}
for (const k of frozen) {
  // The oldest record is the historic approval, even if the sheet was approved again later.
  const record=reopened.get(k)||locked.get(k);
  assert.ok(record);
  assert.deepEqual(record.anchors,lockedViewer.find(s=>key(s)===k).a);
}
const december = array(git('cat-file','blob','952c55598a8da8a65648a5f50794c354b1674d05'));
for (const n of ['0063','0073']) {
  const k='g02629190101:02629_01_1901-'+n+':';
  const approved=locked.get(k)||reopened.get(k);
  assert.ok(approved);
  assert.deepEqual(approved.anchors,december.find(s=>key(s)===k).a);
  assert.deepEqual(JSON.parse(read(approved.report)).anchorAfter,approved.anchors);
  assert.ok(fs.existsSync(approved.approvalRecord));
}
// Sheet 47 was approved at its original anchors. Preserve the pending-review evidence.
const key47 = 'g02629190101:02629_01_1901-0047:';
const approved47 = reopened.get(key47)||locked.get(key47);
assert.ok(approved47);
assert.deepEqual(approved47.anchors,base.sheets.find(s=>key(s)===key47).a);
assert.equal(approved47.report,'data/controls/sheet47-original.json');
assert.equal(hash(approved47.report),git('rev-parse','f1c74a27facdf12e6c9657cf37a25ba1eac6cdb1:'+approved47.report));
assert.equal(approved47.approvalRecord,'docs/sheet47-review.md');
assert.ok(fs.existsSync(approved47.approvalRecord));
assert.equal(sheets.length,260);
assert.equal(base.sheets.length,260);
assert.equal(tracker.entries.length,260);
assert.equal(new Set(sheets.map(key)).size,260);
assert.equal(new Set(sheets.map(s=>s.id)).size,184);
const fullSheets=vm.runInNewContext(html.match(/window\.SHEETS_=(.*?);const san=new SCV/)[1],{SHEETS:sheets},{timeout:1000});
assert.deepEqual(JSON.parse(JSON.stringify(fullSheets)),sheets.map((s,i)=>
  comparison(tracker.entries[i])?{...s,a:base.sheets[i].a}:s));
const counts={}, expected=[];
sheets.forEach((s,i)=>{
  const e=tracker.entries[i], b=base.sheets[i];
  assert.equal(e.key,key(s));
  assert.equal(e.sheet,Number(s.id.slice(-4)));
  assert.equal(e.part,s.part||null);
  assert.deepEqual(e.originalAnchors,b.a);
  assert.deepEqual(e.currentAnchors,s.a);
  assert.deepEqual(s,{...b,a:s.a});
  assert.equal(locked.has(e.key),e.status==='approved');
  assert.ok(['approved','unexamined','candidate_pending_review','retained_original','deferred','rejected'].includes(e.status));
  if(e.status==='candidate_pending_review') {
    assert.notDeepEqual(s.a,b.a);
    const report=JSON.parse(read(e.report));
    assert.equal(report.key,e.key);
    assert.deepEqual(report.anchorAfter,s.a);
    assert.deepEqual(report.anchorBefore,b.a);
  } else if (e.status==='approved') {
    assert.deepEqual(s.a,locked.get(e.key).anchors);
    assert.equal(e.report,locked.get(e.key).report);
  } else assert.deepEqual(s.a,b.a);
  if(e.status!=='unexamined') assert.ok(fs.existsSync(e.report));
  if(unchanged.includes(e.key)){
    assert.equal(e.status,'retained_original');
    const saved=JSON.parse(read(e.report));
    const r=Array.isArray(saved.entries)?saved.entries.find(v=>v.key===e.key):saved;
    assert.ok(r);
    assert.equal(r.key,e.key);
    assert.ok(r.review==='pending'||r.status==='retained_original');
    assert.deepEqual(r.anchorBefore,b.a);
    if(r.anchorAfter)assert.deepEqual(r.anchorAfter,b.a);
    assert.deepEqual(e.currentAnchors,b.a);
  }
  if(unchanged.includes(e.key)||['approved','candidate_pending_review'].includes(e.status)) expected.push(e.key);
  counts[e.status]=(counts[e.status]||0)+1;
});
const selected=vm.runInNewContext(html.match(/const REVIEWED1901=(.*?);/)[1],{SHEETS:sheets},{timeout:1000});
assert.deepEqual(Array.from(selected,key),expected);
console.log({scripts:scripts.length,reviewBlob:tracker.reviewBlob,counts,visible:expected.length});

// Keep both rollback records and the derived inset tied to the reviewed pixels.
const composition=JSON.parse(read('data/controls/sheet65c-joint-20261219.json')).composition;
assert.deepEqual(JSON.parse(html.match(/const drawing65=(.*?);/)[1]),[composition.main,composition.inset]);
const ids65=tracker.entries.filter(e=>e.sheet===65&&['a','c'].includes(e.part));
assert.equal(ids65.length,2);
assert.equal(ids65[0].status,ids65[1].status);
for(const e of ids65) {
  const isVisible=['approved','candidate_pending_review'].includes(e.status);
  if(isVisible)assert.deepEqual(e.currentAnchors, JSON.parse(read('data/controls/sheet65'+e.part+'-joint-20261219.json')).anchorAfter);
}
assert.equal(lock.sheet65.reviewBlob,'9c9f8cf959345e12237e3db7a8bc629a505d2882');
const reviewed65=git('cat-file','blob',lock.sheet65.reviewBlob);
assert.ok(reviewed65.includes(block65));
assert.equal(lock.sheet65.renderSHA256,require('node:crypto').createHash('sha256').update(block65).digest('hex'));
assert.equal(lock.sheet65.compositionBlob,git('rev-parse','8bc1c002cf2fb2f70b4657e431bf87eaac924297:data/controls/sheet65c-joint-20261219.json'));
assert.equal(lock.sheet65.compositionBlob,hash('data/controls/sheet65c-joint-20261219.json'));
for(const e of ids65){
  // Returned to pending when its bottom margin was trimmed. The approved record is kept, and its position must not change.
  assert.ok(e.status==='approved'||(e.status==='candidate_pending_review'&&reopened.has(e.key)));
  assert.deepEqual(e.currentAnchors,array(reviewed65).find(s=>key(s)===e.key).a);
  assert.ok(fs.existsSync((locked.get(e.key)||reopened.get(e.key)).approvalRecord));
}
