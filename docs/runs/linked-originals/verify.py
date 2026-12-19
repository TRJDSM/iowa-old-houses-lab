"""Use existing localhost Safari sampler on exact lab page."""
from margins import *
import subprocess,time,tempfile,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
h=(prior/'live_seam.py').read_text()
mode=sys.argv[1]
data=Path(sys.argv[2]).read_bytes()
out=Path(tempfile.mkdtemp(prefix='continuity-'));print(out)
centers=[[1069,1089],[837,1089],[715,1149],[998,1086],[1256,1087],[710,1100]]
visits=[(0,19),(0,20),(1,19),(2,19),(3,19),(4,19),(5,19),(0,17),(0,19)]
if mode=='reverse':visits=[(0,17),(0,20),(4,19),(3,19),(2,19),(1,19),(0,19)]
if mode=='east':centers=[[2340,1099],[2446,1091],[2100,1125],[2670,1092],[2210,741],[1730,820]];visits=[(0,19),(0,20),(1,19),(1,20),(2,19),(3,19),(4,19),(5,19)]
def latlon(p):return list(toanchors(np.array([web(p)]))[0])
js=h.split('test=br"""')[1].split('"""')[0].replace('[19,20,19]',json.dumps([[z,latlon(centers[i])] for i,z in visits])).replace('const z of','const [z,ll] of').replace('[41.5994530972,-93.627509096]','ll').replace('/00(49|67)\\//.test(t.u)','t.bb.intersects(OV.M.getBounds())')
test=js.encode()
server=h[h.index('class Handler'):].replace("['/snap1','/snap2','/snap3']","['/snap'+str(i) for i in range(1,12)]").replace('monotonic()+43','monotonic()+85').replace('[:1800]','[:6000]').replace('print(s.result)',"""(out/'info.json').write_text(str(s.result));print('done',len(str(s.result)))""")
exec(server)
