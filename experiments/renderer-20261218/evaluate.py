"""Compare coverage at frozen positions and compile compact Safari evidence."""
from inputs import here,cache,log
from PIL import Image
import numpy as np
import json,sys,hashlib,statistics

d=cache['ROOT']/sys.argv[1]
read=lambda p:json.loads((d/p).read_text())
seq=[read(f'seq{i}.json') for i in range(6)]
modes=['control','off','fixed','frame','reviewed']
def rgba(name):return np.asarray(Image.open(d/(name+'.png')).convert('RGBA'),int)
def yellow(pic):
    return (pic[:,:,3]>200)&(pic[:,:,0]-pic[:,:,2]>65)
def dark(pic):
    return (pic[:,:,3]>190)&(pic[:,:,:3].mean(2)<55)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
stats={}
for n in ['may','street','join','gordon','north','clark','clark14']:
    base=rgba(n+'-off')
    y=yellow(base)
    stats[n]={}
    for m in modes+(['other'] if n in ['street','may'] else []):
        im=rgba(n+'-'+m)
        stats[n][m]=dict(yellow_retained=int((y&yellow(im)).sum()),
                         yellow_total=int(y.sum()),opaque=int((im[:,:,3]==255).sum()),
                         border_columns=int(sum(v>.90 for v in dark(im).mean(0))))
        if n=='join':
            # Only the two manually identified scanner strips, excluding vertical lot lines.
            stats[n][m]['scanner_columns']=int((dark(im).mean(0)[np.r_[153:167,300:327]]>.9).sum())
            stats[n][m]['small_structure_yellow']=int(yellow(im)[300:330,150:180].sum())
for n in ['join','gordon','north']:
    left=rgba(n+'-left')[:,:,3]>0
    right=rgba(n+('-second' if n=='join' else '-right'))[:,:,3]>0
    stats[n]['reviewed'].update(overlap=int((left&right).sum()),uncovered=int((~(left|right)).sum()))
timing={}; evidence={}; opacity={}
for i,series in enumerate(seq):
    assert series['rectangles']==seq[0]['rectangles']
    for j,state in enumerate(series['states']):
        k=f'{i}-{j}'
        prior=log['states'][k]
        assert state['z']==prior['z']
        for n,w,h,pb in state['loaded']:
            prev=prior['sheets'][n]
            assert [w,h,pb]==[prev['width'],prev['height'],prev['retained']]
        for row in state['rows']:
            assert row['live'][3]==row['sample']['control'][3]
            point=str(row['u'])
            for m,values in row['sample'].items():
                opacity.setdefault(point,{}).setdefault(m,[]).append(values[3])
        evidence[k]=state
    for mode,z,ms in series['timing']:
        timing.setdefault(mode,[]).append(round(ms/8,4))
for m,values in timing.items():print(m,round(statistics.median(values),3),np.percentile(values,90))
print('opacity',opacity)
for n in ['may','join','gordon','north']:print(n,stats[n])
print('Matches 18 original state dimensions and retained PBX.')
out=dict(inputs=read('inputs.json'),browser=seq[0]['ua'],states=evidence,
         rectangles=seq[0]['rectangles'],crops=stats,origins=seq[2]['inspect'],
         crops_sha256={p.name:digest(p) for p in sorted(d.glob('*.png'))},
         timings_8_draw_ms=[s['timing'] for s in seq])
(here/'results.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
