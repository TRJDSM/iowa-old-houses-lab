"""First-page field check of printed dimensions only. Discard raw temporary PDF."""
from geo import *
import tempfile,subprocess
from urllib.request import urlopen
def check():
    cache['guard'](64*1024**2)
    p=read('plats.json')
    for n in (1049,925):
        u=f'https://maps.polkcountyiowa.gov/plat/{n}.pdf'
        with urlopen(u,timeout=25) as f:
            b=f.read(12*1024**2)
            assert f.geturl()==u and b.startswith(b'%PDF') and b'%%EOF' in b[-1024:]
        render(n,b)
        p[str(n)]=dict(url=u,sha256=hashlib.sha256(b).hexdigest(),size=len(b))
    save('plat-sources.json',p)
def inspect(n):
    s=read('plat-sources.json')[str(n)]
    with urlopen(s['url'],timeout=25) as f:b=f.read(12*1024**2)
    assert hashlib.sha256(b).hexdigest()==s['sha256']
    render(n,b)
def render(n,b):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as t:
        t.write(b);t.flush()
        subprocess.run(['sips','-s','format','png','-Z','1600',t.name,'--out',f'/tmp/oih-plat{n}.png'],check=True)
if __name__=='__main__':check()
