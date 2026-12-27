"""Summarize reproduced SCV probes and their source bytes without archiving imagery."""
import json
import sys
from pathlib import Path

run=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
features=json.loads((run/'coverage-static.json').read_text())
out={}
for case in ('replay-191','replay-192','detail-191','detail-192'):
    label=case.split('-')[-1]
    data=json.loads((scratch/f'safari-{case}'/'results.json').read_text())
    rows=list(data['states'].values())
    results=[]
    for idx, feature in enumerate(features[label]['features']):
        findings=[]
        for state,row in data['states'].items():
            before=row['variants']['ordinary']['probes'][idx]
            after=row['variants']['restored']['probes'][idx]
            area=after['isolated'].get('tested',0)
            if area:
                assert area==before['isolated'].get('tested',0)
                findings.append(dict(state=state,zoom=row['zoom'],DPR=row['dpr'],
                    tested=area,before=before['isolated']['covered'],after=after['isolated']['covered'],
                    combinedBefore=before['combined']['covered'],combinedAfter=after['combined']['covered'],
                    visibility=after['isolated']['status']))
        results.append(dict(feature=feature['feature'],probeStates=findings,
                           allSampledOwnerPixelsRetained=all(x['after']==x['tested'] for x in findings)
                           if findings else None))
    out[case]=dict(states=len(rows),errors=data['errors'],seconds=data['seconds'],
        browser=rows[0]['ua'],rendererSha256=data['renderer_sha256'],results=results,
        responses=data['responses'],
        statesRendered=[dict(id=state,zoom=row['zoom'],DPR=row['dpr'],images=row['images'],
                             variants={n:{field:v[field] for field in ('covered','overlap','coincidentInkProxy',
                                                                       'oppositeStart','roundTripAlphaXor')}
                                       for n,v in row['variants'].items()})
                        for state,row in data['states'].items()])
    print(case, len(rows), data['errors'])
    for r in results:
        p=r['probeStates']
        print(r['feature'],len(p),sorted({(x['zoom'],x['DPR']) for x in p}),
              sum(x['before'] for x in p),sum(x['after'] for x in p),r['allSampledOwnerPixelsRetained'])
(run/'browser-observations.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
