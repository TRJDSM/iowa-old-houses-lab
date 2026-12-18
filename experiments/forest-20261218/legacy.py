"""Read only the public map. Keep address, year and location for the study box."""
import json,re,hashlib
from pathlib import Path
from urllib.request import urlopen
D=Path(__file__).resolve().parent
url='https://trjdsm.github.io/iowa-old-houses/'
b=urlopen(url,timeout=20).read(3000000)
s=b.decode()
lab=(D.parents[1]/'review.html').read_text()
def sheet(t):return next(r for r in json.loads(re.search('const SHEETS=(.*?);',t)[1]) if r['id'].endswith('-0073'))
def renderer(t):return t[t.index('const SCV='):t.index('const SCV=')+len(lab.split('const SCV=')[1].split('window.SHEETS_=')[0])+10]
pins=[]
for m in re.finditer(r'\[(41\.\d+),(-93\.\d+),(18\d\d|1900),"([^"]+)","Des Moines","Polk"',s):
 y,x,yr,addr=m.groups()
 if 41.6029<float(y)<41.6098 and -93.641<float(x)<-93.6298:pins.append([float(y),float(x),int(yr),addr])
d=dict(url=url,sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest(),sheet=sheet(s),sameEntry=sheet(s)==sheet(lab),sameRenderer=renderer(lab)==renderer(s),pins=pins)
print(d['blob'],len(pins),d['sameEntry'],d['sameRenderer'])
print([x for x in pins if 'MONDAMIN' in x[3] or 'NORTON' in x[3] or '1320 ' in x[3]])
for l in s.splitlines():
 if 'new SCV(' in l or 'const SB=' in l:print(l[:160])
if not (D/'legacy.json').exists():(D/'legacy.json').write_text(json.dumps(d,indent=1))
else:assert json.loads((D/'legacy.json').read_text())==d
