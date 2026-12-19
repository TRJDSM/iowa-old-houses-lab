"""Pass the browser.py output directories for refined, cold, south, approved, similarity."""
from north import *
from PIL import Image
dirs=dict(zip(['refined','cold','south','approved','similarity'],map(Path,sys.argv[1:]),strict=True))
def frame(m,i):
    with Image.open(dirs[m]/f'snap{i}.png') as im:
        assert im.size==(850,350)
        return np.asarray(im)
results={}
for name in ['refined','cold','south']:
    results[name]=json.loads((dirs[name]/'info.json').read_text())
for i in range(1,5):
    x=frame('refined',i)
    assert np.array_equal(x,frame('cold',6-i))
    assert x[:,:,3].min()>0
results['minAlpha']=[int(frame('refined',i)[:,:,3].min()) for i in range(1,5)]
results['initialZ20holes']=int(np.sum(frame('similarity',4)[:,:,3]==0))
for k in ['47','48']:
    results[k+'EN']=[error(a[k],o).round(2) for o in obs(k,'checks')]
for name,m,i in [('locked','approved',1),('proposal','refined',1),('seventh','refined',3),('scale','south',2),('enos','south',1)]:
    Image.fromarray(frame(m,i)).convert('RGB').save(here/(name+'.jpg'),quality=91,optimize=True)
record('samples.json',results)
print(results['minAlpha'])
