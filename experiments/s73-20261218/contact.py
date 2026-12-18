from plates import *
def compare(folder):
    root=cache['ROOT']
    prior=root/'frame-2'
    trial=root/folder
    inputs=json.load(open(trial/'inputs.json'))
    assert inputs['73']['anchors']==anc[best]
    inputs['73']['anchors']=a[73]
    assert inputs==json.load(open(prior/'inputs.json'))
    states=[]
    for i in range(6):
        r=json.load(open(trial/f'seq{i}.json'))
        base=json.load(open(prior/f'seq{i}.json'))
        for s,t in zip(r['states'],base['states'],strict=True):
            assert s['loaded']==t['loaded'] and s['z']==t['z']
            states.append(dict(config=r['config'],**s))
        if i==2:
            for key in ('clark','clark14'):assert r['inspect'][key]==base['inspect'][key]
    assert len(states)==18
    out=Image.new('RGB',(1116,1270),N)
    label(out,20,16,'Safari   /   Sheet 63 and 73 together at zoom 19',26)
    label(out,20,54,'Same reviewed trim at Clark. At May only the clipping changes. Gray indicates transparent pixels.',17,gold,False)
    for j,(row,items) in enumerate([
        ('clark14',[(prior,'reviewed','14th   /   Original'),(trial,'reviewed','14th   /   Trial • double mouth remains')]),
        ('clark',[(prior,'reviewed','13th   /   Original'),(trial,'reviewed','13th   /   Trial • symbols still conflict')]),
        ('may',[(trial,'control','May   /   Trial, 200 px PBX'),(trial,'reviewed','May   /   Trial, reviewed trim')])]):
        for i,(directory,mode,title) in enumerate(items):
            img=Image.open(directory/(row+'-'+mode+'.png')).convert('RGBA')
            x=20+548*i;y=92+390*j
            label(out,x,y,title,17)
            out.paste(Image.alpha_composite(Image.new('RGBA',img.size,'#d8dddc'),img),(x,y+24))
    out.save(D/'safari.jpg',quality=91)
    save('browser.json',dict(states=states,ua=r['ua'],cropDigests={p.name:digest(p) for p in trial.glob('*.png')}))
if __name__=='__main__':compare('frame-73')
