"""Run isolated Safari controls and alternative draws on loopback only."""
from inputs import inputs, here, renderer, cache
from http.server import BaseHTTPRequestHandler,HTTPServer
import json, re, secrets, subprocess, time, sys

assets,spec=inputs()
assert re.fullmatch('frame-[0-9]+',sys.argv[1])
out=cache['ROOT']/sys.argv[1]
out.mkdir()
(out/'inputs.json').write_text(json.dumps(spec))
nonce='/'+secrets.token_hex(16)+'/'
pages={'':'''<!doctype html><meta charset=utf-8><title>Sanborn trim comparison</title>
<style>body{margin:0}iframe{border:none}</style><script>
let i=0,f
function next(){
 if(f)f.remove()
 if(i===6){document.body.textContent='Comparison complete. This tab can close.';return}
 f=document.createElement('iframe')
 f.width=i<4?1280:390;f.height=i<4?800:844;f.src='view'+i++
 document.body.append(f)
}
onmessage=e=>{if(e.origin===location.origin&&e.source===f.contentWindow&&e.data==='done')next()}
onload=next
</script>'''}
for i in range(6):
    pages['view'+str(i)]=f'''<!doctype html><meta charset=utf-8><link rel="stylesheet" href="leaflet.css">
<style>body{{margin:0}}#map{{width:100vw;height:100vh}}</style><div id="map"></div>
<script src="leaflet.js"></script><script>const spec={json.dumps(spec)},sequence={i},profile={i//2}
{renderer}
{(here/'test.js').read_text()}</script>'''
class Server(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,b=b'',mime='text/plain'):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if not self.path.startswith(nonce):return self.send_error(404)
        key=re.sub(r'-file/(\d+),/default.jpg$',r'-\1.jpg',self.path[len(nonce):])
        if key in pages:self.reply(pages[key].encode(),'text/html')
        elif key in assets:self.reply(assets[key],{'css':'text/css','js':'application/javascript','jpg':'image/jpeg'}[key.split('.')[-1]])
        else:self.send_error(404)
    def do_POST(self):
        k=self.path[len(nonce):]
        size=int(self.headers.get('Content-Length','0'))
        if (not self.path.startswith(nonce) or not 0<size<1024**2 or (out/k).exists() or
            not re.fullmatch('seq[0-5]\\.json|error|(may|street|clark|clark14|gordon|join|north)-(off|control|fixed|frame|reviewed|first|second|soft|left|right|other)\\.png',k)):
            return self.send_error(400)
        cache['guard'](size)
        (out/k).write_bytes(self.rfile.read(size))
        self.reply()
        if k.endswith('.json'):print(k,flush=True)
with HTTPServer(('127.0.0.1',0),Server) as http:
    http.timeout=1
    subprocess.run(['open','-a','Safari',f'http://127.0.0.1:{http.server_port}'+nonce],check=True)
    stop=time.monotonic()+150
    while not (out/'seq5.json').exists():
        if (out/'error').exists():sys.exit((out/'error').read_text().split('http')[0])
        if time.monotonic()>stop:sys.exit('Timeout')
        http.handle_request()
    print('Crops',len(list(out.glob('*.png'))))
