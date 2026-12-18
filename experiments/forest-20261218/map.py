"""Local-only review. Serve a fixed asset list on loopback."""
from common import *
from http.server import HTTPServer,BaseHTTPRequestHandler
from io import BytesIO
import secrets,subprocess,time
from urllib.parse import urlsplit
def assets():
    cache['guard'](32*1024**2)
    d={}
    log=read('../../docs/runs/20261218T0326Z-verification/safari.json')
    for ext,h in log['assets'].items():
        name='leaflet.'+ext
        d[name]=(cache['ROOT']/'verify-45457'/name).read_bytes()
        assert hashlib.sha256(d[name]).hexdigest()==h
    html=(ROOT/'review.html').read_text()
    d['scv.js']=html[html.index('const SCV='):html.index('window.SHEETS_=')].encode()
    d['']=(here/'map.html').read_bytes()
    d['modern.jpg']=Path(path('2023_2025_nc')).read_bytes()
    parts={}
    bounds=read('../renderer-20261218/results.json')['rectangles']
    for n in (73,63,69,74,79,80):
        fname=str(n)+'.jpg'
        if n in [73,63]:
            r=cache['hit'](dict(type='https',url=rec[n]['source'],kind='jpg'),'jpg')
            assert r['sha256']==rec[n]['sha256']
            d[fname]=Path(r['path']).read_bytes()
        else:
            stream=BytesIO()
            scan(n,rec[n]['sourcePixels']).save(stream,'JPEG',quality=92)
            d[fname]=stream.getvalue()
        parts[str(n)]=dict(c=a[n],k=sheets[n].get('k'),pb=bounds.get(str(n),{}).get('reviewed'))
    trial={'73':anc[best]}
    if (here/'trial.json').exists():trial.update(local('trial.json'))
    assert set(trial)<=set(['63','69','73'])
    data=dict(parts=parts,trial=trial,pins=pins,extent=src['1930']['extent'],
        rings=[r for f in json.load(open(path('parcels')))['features'] for r in f['geometry']['rings']])
    d['data.json']=json.dumps(data).encode()
    return d
if __name__=='__main__':
    test='--test' in sys.argv
    content=assets()
    prefix='/'+secrets.token_hex(12)+'/'
    if test:content['']+=b'<script>'+ (here/'check.js').read_bytes()+b'</script>'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if not self.path.startswith(prefix):return self.send_error(404)
            k=self.path[len(prefix):]
            if test and k.startswith('result?'):
                self.server.result=k[7:][:500];self.send_response(204);self.end_headers();return
            if k not in content:return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type',{'css':'text/css','js':'text/javascript','jpg':'image/jpeg','json':'application/json','':'text/html; charset=utf-8'}[k.split('.')[-1]])
            self.send_header('Content-Length',str(len(content[k])))
            self.end_headers();self.wfile.write(content[k])
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        url=f'http://127.0.0.1:{server.server_port}'+prefix
        subprocess.run(['open','-a','Safari',url],check=True)
        if test:
            server.timeout=1;server.result=None;end=time.monotonic()+45
            while not server.result and time.monotonic()<end:server.handle_request()
            print(server.result);assert server.result and server.result.startswith('OK')
        else:
            print('Safari launched. Keep this terminal open. Control-C stops the server.')
            try:server.serve_forever()
            except KeyboardInterrupt:pass
