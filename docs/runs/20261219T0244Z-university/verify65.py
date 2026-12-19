"""Safari composite test with actual review HTML, direct LOC delivery and unchanged layer drawing."""
from joint import *
import subprocess,time,tempfile,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
h=(D/'live_seam.py').read_text()
path=Path(sys.argv[1]) if len(sys.argv)>1 else root/'review.html'
data=path.read_bytes()
out=Path(tempfile.mkdtemp(prefix='trial65-'));print(out)
locations=[[999,910],[805,875],[700,1098],[1010,1106],[1110,225],[1500,840]]
visits=[[z,anchors(np.array([web(locations[i])]))[0].tolist()] for i,z in [(0,19),(0,20),(1,19),(1,20),(2,19),(3,19),(4,19),(5,19),(0,17),(0,19)]]
if 'reverse' in sys.argv:visits=[visits[3],visits[2],visits[1],visits[0],visits[5],visits[4],visits[8],visits[3]]
js=h.split('test=br"""')[1].split('"""')[0].replace('[19,20,19]',json.dumps(visits)).replace('const z of','const [z,ll] of').replace('[41.5994530972,-93.627509096]','ll').replace('/00(49|67)\\//.test(t.u)','t.bb.intersects(OV.M.getBounds())').replace('wait(18)','wait(12)')
test=js.encode()
server=h[h.index('class Handler'):].replace("['/snap1','/snap2','/snap3']","['/snap'+str(i) for i in range(1,11)]").replace('monotonic()+43','monotonic()+95').replace('[:1800]','[:6000]').replace('print(s.result)',"""(out/'info.json').write_text(str(s.result));print(s.result)""")
exec(server)
