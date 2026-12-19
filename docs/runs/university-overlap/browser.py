"""Safari samples on loopback. Temporary HTML in memory, approved files untouched."""
from north import *
import subprocess,time,tempfile,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
h=(prior/'live_seam.py').read_text()
mode=sys.argv[1]
assert mode in ['approved','similarity','reverse','refined','cold','south']
model={'cold':'similarity','reverse':'similarity','refined':'similarity','south':'approved'}.get(mode,mode)
old=subprocess.check_output(['git','show','80b61463:review.html'],cwd=root).decode()
sheets=json.loads(re.search('const SHEETS=(.*?);',old)[1])
seam=load(('refined' if mode in ['refined','cold'] else model)+'-seam.json')
for s in sheets:
    if s['id'].endswith('0067'):s.update(a=s67,k=seam['clip67'])
    if s['id'].endswith('0049'):s.update(a=load('north.json')[model]['anchors'],k=seam['clip49'])
data=re.sub('const SHEETS=.*?;',lambda m:'const SHEETS='+json.dumps(sheets)+';',old)
data=data.replace('"0049:",','"0047:","0048:","0049:","0067:",').replace('if(t.u.includes(sheet65Id+"/"))','if(t.u.includes(sheet65Id+"/")||/00(49|67)\\//.test(t.u))').encode()
out=Path(tempfile.mkdtemp(prefix='overlap-'));print(out)
centers=[[2340,1099],[2446,1091],[837,1108],[1069,1110],[1387,1116],[1253,1370]]
visits=[(0,19),(0,20),(1,19),(1,20),(0,17),(0,19)]
if mode=='approved':visits+=[(2,19),(3,19),(3,20),(4,19),(5,19)]
if mode=='south':visits=[(4,19),(3,20),(5,19),(2,19)]
if mode in ('reverse','cold'):visits=[(0,17),(1,20),(1,19),(0,20),(0,19)]
def latlon(p):return list(toanchors(np.array([web(p)]))[0])
js=h.split('test=br"""')[1].split('"""')[0].replace('[19,20,19]',json.dumps([[z,latlon(centers[i])] for i,z in visits])).replace('const z of','const [z,ll] of').replace('[41.5994530972,-93.627509096]','ll').replace('/00(49|67)\\//.test(t.u)','t.bb.intersects(OV.M.getBounds())')
test=js.encode()
server=h[h.index('class Handler'):].replace("['/snap1','/snap2','/snap3']","['/snap'+str(i) for i in range(1,12)]").replace('monotonic()+43','monotonic()+110').replace('[:1800]','[:6000]').replace('print(s.result)',"""(out/'info.json').write_text(str(s.result));print('done',len(str(s.result)))""")
exec(server)
