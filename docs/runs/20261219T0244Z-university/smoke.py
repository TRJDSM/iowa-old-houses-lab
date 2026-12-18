"""Safari, one ephemeral tab. Append diagnostics only to verified loopback response."""
import subprocess,time,urllib.request,urllib.parse
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
page=Path(__file__).resolve().parents[3]/'review.html'
data=urllib.request.urlopen('https://trjdsm.github.io/iowa-old-houses-lab/review.html?v=28bffed5',timeout=15).read(4000000)
assert data==page.read_bytes(),'Deployment mismatch'
test=b"""<script>
(async()=>{
 const sleep=ms=>new Promise(r=>setTimeout(r,ms)),out=[]
 try{
 window.addEventListener('error',e=>out.push(e.message));for(const n of [65,67]){
 const q=document.getElementById('q')
 q.value='Sheet '+n
 q.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true}))
 await sleep(1500)
 const l=OV.LY.s1901review,t=l._S.find(s=>s.u.includes('00'+n+'/'))
 if(!t)throw Error('missing '+n)
 for(let j=0;j<3&&!t.img?.naturalWidth;j++)await sleep(500)
 const c=l._cv,p=OV.M.latLngToLayerPoint(t.bb.getCenter()).subtract(l._mn).multiplyBy(l._r)
 const pixels=c.getContext('2d').getImageData(p.x-25,p.y-25,50,50).data
 OV.f.value=43;OV.f.oninput()
 out.push([n,document.visibilityState,OV.M.getZoom(),OV.M._animatingZoom,OV.M._animateToCenter?.distanceTo(t.bb.getCenter()).toFixed(1),Object.values(OV.M._layers).some(i=>i instanceof L.Marker&&i.getLatLng().distanceTo(t.bb.getCenter())<1),OV.cur,t.img?.naturalWidth,t.img?.naturalHeight,OV.M.getCenter().distanceTo(t.bb.getCenter()).toFixed(1),OV.P.style.opacity,pixels.some((v,i)=>i%4===3&&v>0)])
 }
 OV.set('s1901');out.push(OV.cur);OV.set('s1901review')
 }catch(e){out.push(String(e))}
 fetch('/result?'+encodeURIComponent(JSON.stringify(out)))
})()</script>"""
class Handler(BaseHTTPRequestHandler):
    timeout=4
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path.startswith('/result?'):
            self.server.result=urllib.parse.unquote(self.path[8:])[:500]
        if self.path!='/':self.send_response(204);self.end_headers();return
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
        self.end_headers();self.wfile.write(data+test)
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as s:
    s.timeout=1;s.result=None
    subprocess.run(['open','-a','Safari',f'http://127.0.0.1:{s.server_port}/'],check=True)
    end=time.monotonic()+24
    while not s.result and time.monotonic()<end:s.handle_request()
    print(s.result)
