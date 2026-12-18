"""Serve a short lived, loopback-only Safari replay. Run sources.py first."""
from pathlib import Path
import hashlib, json, os, re, runpy, secrets, subprocess, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'scripts'))
cache=runpy.run_path(str(root/'scripts/lab-cache.py'))
cache['guard'](300*1024**2)
work=cache['ROOT']/'verify-45457'
out=work/sys.argv[1]
assert re.fullmatch('replay[0-9]+',sys.argv[1])
out.mkdir()
html=(root/'review.html').read_text()
renderer=html[html.index('const SCV='):html.index('window.SHEETS_=')]
assert hashlib.sha1(b'blob %d\0'%len(html.encode())+html.encode()).hexdigest()=='7bf06210e198b0c6c93ca94ddfa660a86dc10e0c'
sheets=[s for s in json.loads(re.search('const SHEETS=(.*?);',html)[1]) if s['id'][-4:] in ('0063','0073')]
configs=[[w,h,d,z] for w,h,d in [(1280,800,1),(1280,800,2),(390,844,3)] for z in [[15,18,15],[18,15,18]]]
paths={'leaflet.'+ext:work/('leaflet.'+ext) for ext in ('js','css')}
for n in (63,73):
    for w in [150,200,900,1800 if n==63 else 1900]:
        url=f'https://tile.loc.gov/image-services/iiif/service:gmd:gmd415m:g4154m:g4154dm:g02629190101:02629_01_1901-00{n}/full/{w},/0/default.jpg'
        hit=cache['hit'](dict(type='https',url=url,kind='jpg'),'jpg')
        paths[f'{n}/{w},/default.jpg']=Path(hit['path'])
nonce='/'+secrets.token_hex(16)+'/'
pages={'':f"""<!doctype html><meta charset=utf-8><title>Lab verification</title>
<style>iframe{{border:none}}body{{margin:0}}</style><div id="msg">Sanborn verification in progress</div>
<script>
let i=0,frame
function advance(){{
 if(frame)frame.remove()
 if(i===6){{document.getElementById('msg').textContent='Lab verification complete. This tab can close.';return}}
 frame=document.createElement('iframe')
 const [w,h]={json.dumps(configs)}[i]
 frame.width=w; frame.height=h; frame.src='seq'+i++; document.body.append(frame)
}}
onmessage=e=>{{if(e.origin===location.origin && e.source===frame.contentWindow && e.data==='done')advance()}}
advance()
</script>"""}
for i,conf in enumerate(configs):
    pages['seq'+str(i)]=f"""<!doctype html><meta charset=utf-8><link rel="stylesheet" href="leaflet.css">
<style>body{{margin:0}}#map{{width:100vw;height:100vh;background:white}}</style><div id="map"></div>
<script>const config={json.dumps(conf)},sequence={i},sheets={json.dumps(sheets)}
Object.defineProperty(window,'devicePixelRatio',{{value:config[2]}})</script>
<script src="leaflet.js"></script><script>{renderer}
{(here/'replay.js').read_text()}</script>"""
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,data=b'',mime='text/plain'):
        self.send_response(200)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        k=self.path[len(nonce):]
        if not self.path.startswith(nonce): self.send_error(404);return
        if k in pages: self.reply(pages[k].encode(),'text/html')
        elif k in paths: self.reply(paths[k].read_bytes(),{'js':'application/javascript','css':'text/css','jpg':'image/jpeg'}[k.split('.')[-1]])
        else: self.send_error(404)
    def do_POST(self):
        k=self.path[len(nonce):]
        size=int(self.headers.get('Content-Length','0'))
        if (not self.path.startswith(nonce) or not re.fullmatch(r'error|[0-5]-[0-2](?:-(?:63|73|both)\.png|\.json)',k)
                or not 0<size<12*1024**2 or (out/k).exists()):
            self.send_error(400);return
        cache['guard'](size)
        (out/k).write_bytes(self.rfile.read(size))
        self.reply()
        if k.endswith('json'): print(k,flush=True)

with HTTPServer(('127.0.0.1',0),Handler) as server:
    server.timeout=1
    subprocess.run(['open','-a','Safari',f'http://127.0.0.1:{server.server_port}'+nonce],check=True)
    deadline=time.monotonic()+180
    while not (out/'5-2.json').exists():
        if (out/'error').exists(): sys.exit((out/'error').read_text().split('http')[0])
        if time.monotonic()>deadline: sys.exit('Incomplete replay')
        server.handle_request()
    print('done',len(list(out.glob('*.png'))),'canvas captures')
