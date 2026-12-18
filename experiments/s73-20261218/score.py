from solve import *
choice=read('choice.json')
assert digest('choice.json')=='b58b2771b081ed49ea6ecf4ee649f5d474ca15844207f4393cf66310c8df00fe'
assert choice['freeze']==frozen and choice['script']==digest('solve.py')
best=choice['chosen']
models=choice['models']
anc={k:models[k]['anchors'] for k in ('original','translation',best)}
def stats(e):
    z=np.linalg.norm(e,axis=-1)
    return dict(n=len(z),meanEN=np.mean(e,0),median=np.median(z),p95=np.percentile(z,95),worst=max(z),rmse=rms(z),rmse_m=.3048*rms(z))
def normal(s,anc):
    n=int(s['neighbor'][-5:-1])
    assert s['neighborAnchors']==a[n]
    p=ft(viewer_web(anc,s['uv']))
    q=ft(viewer_web(a[n],s['neighborUV']))
    delta=p-q
    if s['kind']=='point':return np.linalg.norm(delta)
    assert s['neighborRotationCW']==0
    step=np.eye(2)[int(s['kind']=='vertical')]*.001
    v=ft(viewer_web(a[n],s['neighborUV']+step))-q
    return abs(np.linalg.det([v,delta]))/np.linalg.norm(v)
def test():
    res=read('reserved.json')
    ob={**O,**res}
    report={}
    for name,anc73 in anc.items():
        vals={k:err(o,anc73 if o['n']==73 else a[o['n']]) for k,o in ob.items()}
        by={g:stats([v for k,v in vals.items() if k in subset]) for g,subset in
            {'fit':list(O)[:8],'allT':res,'northClark':['73-8','73-9'],'southClark':['73-10','73-11','73-12'],
             **{g:[k for k,o in res.items() if o['group']==g] for g in ('B1W','B2','B3E')}}.items()}
        report[name]=dict(EN=vals,stats=by)
        print(name,{k:[round(float(t[x]),1) for x in ['median','p95','worst','rmse']] for k,t in by.items()})
    for k in ob:
        print(k,*[np.round(report[t]['EN'][k],1) for t in (['original',best] if ob[k]['n']==73 else [best])])
    joins=[]
    for s in rec[73]['seams']:
        row=dict(neighbor=s['neighbor'],feature=s['feature'],kind=s['kind'],feet={k:normal(s,v) for k,v in anc.items()})
        print(s['feature'],np.round(list(row['feet'].values()),1))
        joins.append(row)
    probes=np.vstack([basis,[1,1],[o['uv'] for o in res.values()]])
    check=ft(viewer_web(anc[best],probes))
    tests={k:v for k,v in models[best]['folds'].items()}
    tests['robust']=fit(training,best,True)
    for i in range(8):tests[str(i)]=fit(training[:i]+training[i+1:],best)
    for g,indices in [('block1',[0,1]),('block2',[2,3,4,5]),('block3',[6,7])]:
        tests[g]=fit([o for i,o in enumerate(training) if i not in indices],best)
    influence={g:np.linalg.norm(ft(viewer_web(t['anchors'],probes))-check,axis=1) for g,t in tests.items()}
    print('sensitivity',[(k,round(float(max(v)),2)) for k,v in influence.items()])
    west=[o for i,o in enumerate(training) if i in [3,4,6]]
    east=[o for o in training if o not in west]
    line=fit(east,'translation')
    save('score.json',dict(choice=digest('choice.json'),units='international feet, prediction minus reference, UTM grid E/N corrected for local scale',
         scores=report,seams=joins,probeUV=probes,modelShift=influence,
         eastOnlyTranslationRMSonWest=rms([np.linalg.norm(err(o,line['anchors'])) for o in west]),
         lostLineage='No fit after removing P2017. No well supported x scale with either frontage family removed.'))
if __name__=='__main__':test()
