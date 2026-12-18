// Run from clean lab main with a pinned research commit argument. Stage separately after integrity checks.
const fs=require('node:fs'), assert=require('node:assert/strict'), git=(...v)=>require('node:child_process').execFileSync('git',v,{encoding:'utf8'}).trim()
const sha=process.argv[2], dir='docs/runs/20261219T0244Z-university'
assert.match(sha,/^[0-9a-f]{40}$/)
assert.equal(git('status','--porcelain'),'')
const read=p=>fs.readFileSync(p,'utf8'), research=p=>JSON.parse(git('show',sha+':'+dir+'/'+p+'.json'))
const models=research('models'), scores=research('scores'), file='data/placement-tracker.json', t=JSON.parse(read(file))
let html=read('review.html')
assert.equal(t.reviewBlob,git('hash-object','review.html'))
assert.equal(t.approvedCount,12)
const sheets=JSON.parse(html.match(/const SHEETS=(.*?);/)[1]),pending='candidate_pending_review',reports={}
assert(!t.entries.some(e=>e.status===pending))
for(const [k,model,note] of [
 ['65c','translation','Provisional single-block improvement. Inspect alley at 47 and remaining 65a split.'],
 ['67','axis','Check North and Indiana across 8th, deterioration at 5th and Indiana and residual at 49.']
]){
 const i=t.entries.findIndex(e=>e.sheet+(e.part||'')===k),e=t.entries[i],m=models[k][model]
 assert.equal(e.status,'deferred')
 assert.deepEqual(e.originalAnchors,models[k].original.anchors)
 assert.deepEqual(e.originalAnchors,sheets[i].a)
 const report='data/controls/sheet'+k+'-pending-20261219.json'
 assert(!fs.existsSync(report))
 reports[report]={key:e.key,status:pending,anchorBefore:e.originalAnchors,anchorAfter:m.anchors,priorEntry:{...e},model,note,
  evidence:'https://github.com/TRJDSM/iowa-old-houses-lab/blob/'+sha+'/'+dir+'/PROGRESS.md',
  checkFeet:'Reserved parcel discrepancies in plan order, one registration family. No absolute accuracy guarantee.',
  original:scores[k].original.dist,trial:scores[k][model].dist}
 Object.assign(e,{status:pending,currentAnchors:m.anchors,report,note})
 sheets[i].a=m.anchors
}
const rollback=Object.fromEntries(t.entries.filter(e=>e.status===pending||[63,73].includes(e.sheet)).sort((a,b)=>a.key.localeCompare(b.key)).map(e=>[e.key,e.originalAnchors]))
html=html.replace(/const SHEETS=.*?;/,'const SHEETS='+JSON.stringify(sheets)+';')
 .replace(/window\.SHEETS_=SHEETS.map\(s=>\{const a=.*?\[s.id\+/, 'window.SHEETS_=SHEETS.map(s=>{const a='+JSON.stringify(rollback)+'[s.id+')
 .replace('"0063:","0073:"]','"0063:","0065:c","0067:","0073:"]')
 .replace('No pending candidates.','Sheets 65c and 67 await human review. Choose 1901 Full Map to compare their originals.')
const write=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n')
for(const [p,v] of Object.entries(reports))write(p,v)
fs.writeFileSync('review.html',html)
t.reviewBlob=git('hash-object','review.html')
write(file,t)
git('diff','--check')
