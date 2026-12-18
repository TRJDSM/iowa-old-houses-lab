"""Read-only inventory of potential contacts and documented evidence, never an adjustment."""
from pathlib import Path
import sys,json,re,collections
from shapely.geometry import Polygon,Point
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'scripts'))
from lab_coordinates import viewer_web,grid_xy
def read(path):return json.loads((root/path).read_text())
sheets=json.loads(re.search('const SHEETS=(.*?);',(root/'review.html').read_text())[1])
entries={e['key']:e for e in read('data/placement-tracker.json')['entries']}
locked={r['key'] for r in read('data/approved-anchors.json')['approvals']}
reg=read('data/history/2026-12-17/register.json')
quant={k for k,r in reg.items() if r['models']}
selected={s['id']+':'+s.get('part',''):s for s in sheets}
assert set(selected)==set(entries)
def name(k):return str(entries[k]['sheet'])+(entries[k]['part'] or '')
mask={k:Polygon(s.get('k',[[0,0],[1,0],[1,1],[0,1]])) for k,s in selected.items()}
geo={k:Polygon(grid_xy(viewer_web(s['a'],list(mask[k].exterior.coords)))) for k,s in selected.items()}
assert all(p.is_valid for p in geo.values())
def contacts(buffer):
    return {k:{j for j,q in geo.items() if k!=j and p.distance(q)<=buffer} for k,p in geo.items()}
def groups(graph,keys):
    todo=set(keys);res=[]
    while todo:
        todo_group={todo.pop()};group=set()
        while todo_group:
            i=todo_group.pop();group.add(i)
            new=graph[i]&todo
            todo-=new;todo_group|=new
        res.append(sorted(map(name,group)))
    return sorted(res,key=len,reverse=True)
ties={k:set() for k in selected};visible={k:set() for k in selected}
counts=collections.Counter()
for k in quant:
    report=read(entries[k]['report'])
    row,=[e for e in report.get('entries',[report]) if e['key']==k]
    for tie in row.get('seams',[]):
        j=tie['neighbor']
        ties[k].add(j);ties[j].add(k)
        counts[name(k)]+=1
        if mask[k].covers(Point(tie['uv'])) and mask[j].covers(Point(tie['neighborUV'])):
            visible[k].add(j);visible[j].add(k)
def info(g):
    return dict(pairs=sum(map(len,g.values()))//2,nonisolated=sum(bool(v) for v in g.values()),
                components=list(map(len,groups(g,g)))[:10],near_approved=len(set.union(*(g[k] for k in locked))-locked))
result=dict(scans=len(set(s['id'] for s in sheets)),crops=len({(s['id'],s['r']) for s in sheets}),
            masked=sum('k' in s for s in sheets),ties=info(ties),static_ties=info(visible),
            reported_ties={name(k):sorted(map(name,v)) for k,v in ties.items() if v},
            static_components=[c for c in groups(visible,visible) if len(c)>1])
for b in [0,10]:
    g=contacts(b)
    result[str(b)]=dict(summary=info(g),approved_components=groups(g,locked))
    if b:continue
    result['clusters']={}
    for ids in [[63,73],[49,50,67],[156,165],[162,163,172],[175,176],[25,'26a',28]]:
        core={k for k in g if name(k) in set(map(str,ids))}
        assert len(core)==len(ids)
        outer=set.union(*(g[k] for k in core))-core
        direct=set.union(*(visible[k] for k in core))-core
        result['clusters'][str(ids)]=dict(outer=sorted(map(name,outer)),measured=sorted(map(name,outer&quant)),
            locked=sorted(map(name,outer&locked)),static_reported_links=sorted(map(name,direct)))
print(json.dumps(result,indent=1))
