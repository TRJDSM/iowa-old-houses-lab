"""Reproduce frozen inputs and predictions, then stratify decisions by case."""
from pathlib import Path
from collections import Counter
import json,runpy,sys,tempfile,csv,hashlib
import numpy as np

bench=Path(sys.argv[1])
seed=json.loads((bench/'reveal.json').read_text())['seed']
with tempfile.TemporaryDirectory() as tmp:
    script=Path(__file__).with_name('benchmark.py')
    sys.argv=[str(script),tmp,str(seed)]
    result=runpy.run_path(str(script))
    for p in Path(tmp).iterdir():
        assert p.read_bytes()==(bench/p.name).read_bytes(), p.name
cases=result['cases']
errors=result['errors']
edge=result['edge']
summary=[]
for family in result['families']+['all']:
    rows=[c for c in cases if family=='all' or c['family']==family]
    chosen=np.array([not c['decision'].startswith('defer') for c in rows])
    moved=np.array([not c['decision'].startswith('defer') and c['decision']!='keep' for c in rows])
    residuals=np.array(errors[family,'policy'])
    bad=np.percentile(np.linalg.norm(residuals,axis=2),95,axis=1)>15
    original=np.array(errors[family,'keep'])
    unchanged=np.max(np.abs(original),axis=(1,2))==0
    stats=result['metrics'](residuals[chosen]) if chosen.any() else ['']*7
    row=[family,len(rows),sum(moved),sum(chosen&~moved),sum(~chosen),sum(unchanged&moved),sum(bad&chosen),*stats]
    summary.append(row);print(*row)
with (bench.parent/'decisions.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('family N moves keeps defers false_moves unsupported decided_median p95 worst biasE biasN boundary95 interior95'.split())
    w.writerows(summary)
