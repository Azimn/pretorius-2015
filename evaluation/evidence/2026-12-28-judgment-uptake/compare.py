import json,collections
from pathlib import Path
p=Path(__file__).parent
summary={}
for prefix in ('','transfer-','adaptive-'):
    a,b=([json.loads(x) for x in (p/(prefix+n+'.jsonl')).read_text().splitlines()] for n in ('baseline','candidate'))
    assert len(a)==len(b)
    counts=collections.Counter(y['trace']['uptake_kind'] for y in b if y['trace']['route']=='judgment_uptake')
    for y in b:
        if y['trace']['route']=='judgment_uptake':
            assert all(y['trace'][f] is False for f in ['verified_fact','commitment_created','document_inspected','evidence_received','assent_inferred'])
    def norm(x): return {k:v if k!='trace' else {j:w for j,w in v.items() if j!='elapsed_ms'} for k,v in x.items() if k!='mode'}
    summary[prefix or 'matched']={'turns_per_arm':len(a),'repairs':[sum(x['trace']['route']=='repair' for x in rows) for rows in (a,b)],'uptake':dict(counts),'exact':sum(norm(x)==norm(y) for x,y in zip(a,b)),'calls':[sum(x['trace']['calls'] for x in rows) for rows in (a,b)]}
    if prefix!='adaptive-':
        for x,y in zip(a,b):
            if y['trace']['route']=='judgment_uptake':
                assert x['trace']['route']=='repair'
                assert x['input']==y['input']
                assert not (y['visitor'].endswith(('-expired','-provided','-actual','-quoted','-other','-third','-negated','-pivot','-compound','-question')))
(p/'metrics.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
