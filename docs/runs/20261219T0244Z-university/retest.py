"""Use pinned browser harness with temporary geometry only. Default split or seamless main."""
from joint import *
import tempfile,subprocess,time,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
h=(D/'live_seam.py').read_text()
old=subprocess.check_output(['git','show','28bffed5:review.html'],cwd=root).decode()
mode=sys.argv[1]
assert mode in ('split','main','actual')
out=Path(tempfile.mkdtemp(prefix='retest-'));print(out)
def polygon(k,points):return [uv(k,x,y) for x,y in points]
sheets=json.loads(re.search('const SHEETS=(.*?);',old)[1])
for r in sheets:
    k=str(int(r['id'][-4:]))+r.get('part','')
    if k=='49':
        if mode!='actual':r['a']=b49.tolist()
        r['k']=polygon(k,[(0,0),(800,0),(800,111),(1515,111),(1515,119),(2280,119),(2280,0),(2400,0),(2400,2811),(0,2811)])
    if k=='67':r['k']=polygon(k,[(0,0),(2400,0),(2400,2817),(1560,2817),(1560,2632),(820,2632),(820,2619),(0,2619)])
    if k in ('65a','65c'):r['a']=(ba if k=='65a' else bc).tolist()
    if k=='65a' and mode=='main':
        r.update(r='full',a=cut(0,0,2400,2817).tolist(),k=[[x/2400,y/2817] for x,y in [(672,0),(2400,0),(2400,2817),(0,2817),(0,1781),(672,1781)]])
data=re.sub('const SHEETS=.*?;',lambda m:'const SHEETS='+json.dumps(sheets)+';',old)
data=data.replace('"0065:c",','"0047:","0065:a",'+('' if mode=='main' else '"0065:c",')).encode()
centers=[[2340,1099],[999,910],[1000,1081],[2446,1091]]
def latlon(p):return list(anchors(np.array([web(p)]))[0])
visits=[[z,latlon(centers[i])] for i,z in [(0,19),(0,20),(1,19),(1,20),(2,19),(3,19),(0,19)]]
js=h.split('test=br"""')[1].split('"""')[0].replace('[19,20,19]',json.dumps(visits)).replace('const z of','const [z,ll] of').replace('[41.5994530972,-93.627509096]','ll').replace('/00(49|67)\\//.test(t.u)','t.bb.intersects(OV.M.getBounds())').replace('out.push([z,','out.push([z,')
test=js.encode()
server=h[h.index('class Handler'):].replace("['/snap1','/snap2','/snap3']","['/snap'+str(i) for i in range(1,8)]").replace('monotonic()+43','monotonic()+85').replace('[:1800]','[:6000]').replace('print(s.result)',"""(out/'info.json').write_text(str(s.result));print('done',len(str(s.result)))""")
exec(server)
