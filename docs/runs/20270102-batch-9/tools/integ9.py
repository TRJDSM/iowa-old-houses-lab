"""Write one batch into the lab viewer, main viewer, tracker, lock and controls. Run from the repository root."""
import json,re,subprocess,os,sys,importlib
S='SCRATCH'; W0=sys.argv[1]; sys.path[:0]=[W0,S+'/edge']; PL=importlib.import_module(os.environ.get('PLAN','plan1')); from viewer import once
J=lambda p:json.load(open(p))
def W(p,o,i): open(p,'w').write(json.dumps(o,indent=i,ensure_ascii=False)+'\n')
run=PL.RUN; os.makedirs(run,exist_ok=True); D=PL.DATE; RO='data/controls/reopened-approvals-20261231.json'
N={str(int(l['key'].split('-')[1].split(':')[0]))+l['key'].split(':')[-1]:l for l in J(W0+'/N.json').values()}; FT=J(W0+'/feet.json')
SP=()
RD=lambda q:[[round(float(x),10) for x in z] for z in q]
PC=J(PL.PIECES)
old=J(PL.PREV); h=open('review.html').read(); TR=json.loads(re.search(r'const reviewTrims=(.*?);\n',h)[1]); SO=json.loads(re.search(r'const revisedSouthMasks=(.*?);\n',h)[1]); M47=json.loads(re.search(r'const margin47=(.*?);\n?if',h,re.S)[1]); M65=M47['main']; M47=M47['s47']
t=J('data/placement-tracker.json'); E={e['key']:e for e in t['entries']}; order=list(E); bs={s['id']+':'+(s.get('part')or''):s for s in J('data/baseline-1901.json')['sheets']}
lock=J('data/approved-anchors.json'); ro=J(RO); cr=J('data/placement-confidence.json'); C={e['key']:e for e in cr['entries']}; nm=lambda k:str(E[k]['sheet'])+(E[k]['part'] or '')
import math
def part(a,r0,r1):
    # chosen anchors are for the whole scan; the sheet list stores a part's own corners
    if (r0 or 'full')=='full' or (r1 or 'full')!='full' or n not in getattr(PL,'FULLFRAME',()): return a
    x,y,w,h=[float(v)/100 for v in r0[4:].split(',')]; M=lambda p:(p[1],-math.log(math.tan(math.pi/4+p[0]*math.pi/360)))
    A,B,D=map(M,a); f=lambda u,v:(lambda X,Y:[round(math.degrees(2*math.atan(math.exp(-Y))-math.pi/2),10),round(X,10)])(*[A[i]+u*(B[i]-A[i])+v*(D[i]-A[i]) for i in(0,1)])
    return [f(x,y),f(x+w,y),f(x,y+h)]
num=lambda v:[num(x) for x in v] if isinstance(v,list) else int(v) if isinstance(v,float) and v==int(v) else v
assert set(N)==set(PL.META); mv=J(W0+'/mv.json'); rep=dict(old); ent=[]; MV={}; WAS={}; NEW=[]
for n in sorted(N,key=lambda n:(int(re.match(r'\d+',n)[0]),n)):
    l=N[n]; k=l['key']; e=E[k]; b=bs[k]; ap=e['status']=='approved'; conf,txt,lim=PL.META[n]; conf=conf or C[k]['confidence']; prevrep=old.get(k); cura=num(part(mv[n],b.get('r'),l.get('r'))) if n in PL.MOVED else e['currentAnchors']; r={}
    if (b.get('r') or 'full')!=(l.get('r') or 'full'): r.update(r='full',a=num(l['a']))
    r['k']=num([[round(x,10),round(y,10)] for x,y in l['k']]); (None if n in SP else rep.update({k:r})); prev=prevrep or {'k':TR.get(k) or SO.get(k) or (M47 if n=='47' else M65 if n in SP else b.get('k'))}
    if ap:
        a=lock['approvals'].pop(next(i for i,a in enumerate(lock['approvals']) if a['key']==k)); ro['approvals'].append(a)
    elif e['status'] not in('candidate_pending_review','retained_original'): NEW.append(k)
    d=dict(key=k,sheet=e['sheet'],part=e['part'],review='pending',confidence=conf,wasApproved=ap,feet=FT[n],anchorBefore=e['originalAnchors'],anchorAfter=cura,displayBefore=prev if k not in NEW else None,displayAfter=r,before=dict(status=e['status'],report=e['report'],note=e['note'],currentAnchors=e['currentAnchors']),change=txt,limitations=lim)
    if n in PL.MOVED: MV[k]=cura; WAS[k]=e['currentAnchors']
    if cura!=e['originalAnchors']:
        d['status']='candidate_pending_review'; own=n in PL.MOVED or n in getattr(PL,'REISSUE',()) or 'anchorAfter' not in J(e['report']); rp=f'{run}/{n}.json' if own else e['report']; e.update(status='candidate_pending_review',currentAnchors=cura,report=rp)
        if own: W(rp,{**d,'evidence':run+'/README.md'},1)
    else: d['status']='retained_original'; e.update(status='retained_original',report=run+'/decisions.json')
    ent.append(d); e['note']=txt+(' Remaining: '+lim if lim else '')+' Awaiting owner review.'
    C[k]['confidence']=conf; C[k]['history'].append(dict(date=D,confidence=conf,reason=txt+(' Remaining: '+lim if lim else '')+(' Previously approved; returned to pending because its display changed.' if ap else ''),source=[run+'/README.md',run+'/decisions.json'],basis='2017 parcel block edges against printed lines, neighbouring sheets, and before and after renders from live LOC images with lost building and lost ink checks.'))
ro['note']='Original approval records for sheets returned to pending after an owner-authorized display change. Restore these only with the matching displayBefore in the decisions.json of the run that changed them (docs/runs/20261231-seam-cleanup onward). Some have since been approved again with new records. A sheet reopened twice has two records, oldest first.'
t['unchangedReview']=[k for k in order if E[k]['status']=='retained_original']; t['approvedCount']=len(lock['approvals'])
W(PL.REP,rep,1); W(run+'/decisions.json',dict(schema='oih-next-batch-v1',date=D,entries=ent),1); W(RO,ro,2); W('data/approved-anchors.json',lock,2)
f=lambda ks:[nm(k) for k in sorted(ks,key=lambda k:(E[k]['sheet'],E[k]['part'] or ''))]; L=lambda x:x[0] if len(x)==1 else ' and '.join(x) if len(x)==2 else ', '.join(x[:-1])+', and '+x[-1]
cand=[k for k in order if E[k]['status']=='candidate_pending_review']; un=t['unchangedReview']; pend=cand+un
note=f"{t['approvedCount']} approved placements. Sheet{'s' if len(cand)>1 else ''} {L(f(cand))} await human review. Choose 1901 Full Map to compare their originals. {len(un)} provisional unchanged placements await human review: {L(f(un))}. No coordinate changes; preliminary review is not certification. Small Street alignment remains uncertain near Pennsylvania and E 9th on Sheets 182 and 183."
K=lambda s:s['id']+':'+(s.get('part')or''); ak=lambda a:json.dumps(a,separators=(',',':'))
O47='// Owner-authorized trim of 47. The pinned margin exception above stays as approved history.\n{const k47="g02629190101:02629_01_1901-0047:",s47=sanReviewed._S.find(t=>t.u.includes("1901-0047/"));if(s47&&edgeRepairs[k47])s47.k=edgeRepairs[k47].k;}\n'
def common(h):
    h=once(h,re.search(r'const edgeRepairs=.*?;\n',h)[0],'const edgeRepairs='+ak(rep)+';\n')
    if O47 not in h: nl='\n'; h=once(h,nl+'const SHEETS20=',nl+O47+'const SHEETS20=')
    assert ak(PC) in h
    return re.sub(r'(s1901review:)"[^"]*"',lambda m:m[1]+json.dumps(note),h,count=1)
h=common(h)
for k,a in MV.items():
    o=WAS[k]; st=h.index('const SHEETS='); pt=E[k]['part']; arr=json.loads(re.search(r'const SHEETS=(.*?);',h)[1]); i=next(i for i,s in enumerate(arr) if K(s)==k); assert arr[i]['a']==o,k; was=json.dumps(arr[i],separators=(',',':'),ensure_ascii=False); assert h.count(was)>=1,k; j=h.index(was,st); h=h[:j]+json.dumps({**arr[i],'a':a},separators=(',',':'),ensure_ascii=False)+h[j+len(was):]
m=re.search(r'const REVIEWED1901=SHEETS\.filter\(s=>(\[.*?\])\.includes',h); h=once(h,m[1],ak(json.loads(m[1])+NEW))
m=re.search(r'(window\.SHEETS_=SHEETS\.map\(s=>\{const a=)(\{.*?\})(\[s\.id)',h); cm=set(json.loads(m[2]))|{k for k in cand if E[k]['sheet']!=27}
h=h[:m.start(2)]+'{'+','.join(json.dumps(k)+':'+ak(E[k]['originalAnchors']) for k in sorted(cm))+'}'+h[m.end(2):]; open('review.html','w').write(h)
t['reviewBlob']=subprocess.check_output(['git','hash-object','review.html'],text=True).strip(); W('data/placement-tracker.json',t,2); W('data/placement-confidence.json',cr,2)
p=S+'/main-site/index.html'; x=open(p,newline='').read(); Z=x; x=common(x); m=re.search(r'const REVIEWED1901=(\[.*?\]);',x); hs={K(s):s for s in json.loads(re.search(r'const SHEETS=(.*?);',x)[1])}; assert not {K(s) for s in json.loads(m[1])}&set(NEW)
RV0=json.loads(m[1])
for q in RV0:
    if K(q) in MV: q['a']=MV[K(q)]
s=json.dumps(RV0,separators=(',',':'),ensure_ascii=False)[:-1]+''.join(','+json.dumps({**hs[k],**({'a':MV[k]} if k in MV else {})},separators=(',',':'),ensure_ascii=False) for k in NEW)+']'; x=x[:m.start(1)]+s+x[m.end(1):]
m=re.search(r'window\.REVIEW_STATUS_1901=(\{.*?\});',x); d=json.loads(m[1]); d.update({k:'pending human review' for k in pend}); x=once(x,m[1],ak(d)); open(p,'w',newline='').write(x)
G=lambda z:re.search(r'const SHEETS=(.*?);',z)[1]; assert G(Z)==G(x)
ls={K(s):s for s in json.loads(G(h))}; RV=json.loads(re.search(r'const REVIEWED1901=(\[.*?\]);',x)[1]); ok={k for k in order if k in pend or E[k]['status']=='approved'}
assert {K(s) for s in RV}==ok and all(ls[K(s)]['a']==s['a'] for s in RV) and {k for k,v in d.items() if v!='approved'}==set(pend)
for src,name in((h,'lab'),(x,'main')):
    er=json.loads(re.search(r'const edgeRepairs=(.*?);\n',src)[1]); LS=ls if name=='lab' else {K(z):z for z in RV}
    for n,l in N.items():
        if n in SP: continue
        d={**LS[l['key']],**er[l['key']]}; assert (d.get('r')or'full')==(l.get('r')or'full'),(name,n); assert len(d['k'])==len(l['k'])
        for q in 'ak': assert max(abs(a-b) for P,Q in zip(d[q],l[q]) for a,b in zip(P,Q))<1e-9,(name,n,q)
print(len(RV),'visible',t['approvedCount'],'approved',len(pend),'pending',f(pend),'reopened',len(ro['approvals']),'repairs',len(rep))
