"""Safari, one ephemeral tab. Append diagnostics only to verified loopback response."""
import subprocess,time,urllib.request,urllib.parse
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
page=Path(__file__).resolve().parents[3]/'review.html'
import subprocess,tempfile
data=subprocess.check_output(['git','show','28bffed5:review.html'],cwd=page.parent)
out=Path(tempfile.mkdtemp(prefix='seams-'))
print(out)
test=br"""<script>
(async()=>{
 const sleep=ms=>new Promise(r=>setTimeout(r,ms)),out=[]
 try{
 const layer=OV.LY.s1901review
 const wait=async n=>{const l=layer._S.filter(t=>/00(49|67)\//.test(t.u))
 for(let i=0;i<n&&l.some(t=>!t.img||t.pend);i++)await sleep(400)
 return l}
 for(const z of [19,20,19]){
 OV.M.setView([41.5994530972,-93.627509096],z,{animate:false})
 await sleep(350)
 const layers=await wait(18)
 const center=OV.M.latLngToLayerPoint(OV.M.getCenter()).subtract(layer._mn).multiplyBy(layer._r)
 const frame=document.createElement('canvas');frame.width=850;frame.height=350
 frame.getContext('2d').drawImage(layer._cv,center.x-425,center.y-175,850,350,0,0,850,350)
 const widths=layers.map(t=>[t.u.split('/').slice(-5)[0].slice(-4),t.img?.naturalWidth,t.pb])
 out.push([z,layer._r,widths])
 await fetch('/snap'+out.length,{method:'POST',body:await new Promise(r=>frame.toBlob(r))})
 }
 }catch(e){out.push(String(e))}
 fetch('/result?'+encodeURIComponent(JSON.stringify(out)))
})()</script>"""
class Handler(BaseHTTPRequestHandler):
    timeout=4
    def log_message(self,*args):pass
    def do_POST(self):
        size=int(self.headers['Content-Length'])
        assert self.path in ['/snap1','/snap2','/snap3'] and 0<size<1500000
        (out/(self.path[1:]+'.png')).write_bytes(self.rfile.read(size))
        self.send_response(204);self.end_headers()
    def do_GET(self):
        if self.path.startswith('/result?'):
            self.server.result=urllib.parse.unquote(self.path[8:])[:1800]
        if self.path!='/':self.send_response(204);self.end_headers();return
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
        self.end_headers();self.wfile.write(data+test)
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as s:
    s.timeout=1;s.result=None
    subprocess.run(['open','-a','Safari',f'http://127.0.0.1:{s.server_port}/'],check=True)
    end=time.monotonic()+43
    while not s.result and time.monotonic()<end:s.handle_request()
    print(s.result)
