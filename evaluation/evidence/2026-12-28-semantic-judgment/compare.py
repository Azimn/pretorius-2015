import json,collections
from pathlib import Path
p=Path(__file__).parent
def load(name):
    return [json.loads(l) for l in (p/name).read_text().splitlines()]
def stable(x):
    x=dict(x);x.pop('mode',None);x['trace']=dict(x['trace']);x['trace'].pop('elapsed_ms',None);return x
a,b=[list(map(stable,load(n+'.jsonl'))) for n in ('baseline','candidate')]
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert len(a)==len(b)
assert all(x['trace']['route']=='repair' and y['trace']['route']=='detail_judgment' and
           not any(y['trace'][k] for k in ('verified_fact','document_inspected','independence_verified','commitment_created','assent_inferred')) for x,y in changes)
assert all(y['visitor'].startswith(('dev-','held-')) for x,y in changes)
c,d=[load(n+'.jsonl') for n in ('adaptive-baseline','adaptive-candidate')]
result={'matched_visits':len({x['visitor'] for x in a}),'turns_per_arm':len(a),
 'unchanged':len(a)-len(changes),'repairs':[sum(x['trace']['route']=='repair' for x in rows) for rows in (a,b)],
 'recovered':dict(collections.Counter(y['visitor'].split('-')[0] for x,y in changes)),
 'adverse_visits_unchanged':len({x['visitor'] for x in a if x['visitor'].startswith(('adverse-','expired-','no-detail-'))}),
 'model_calls':[sum(x['trace']['calls'] for x in rows) for rows in (a,b)],
 'adaptive_turns':[len(c),len(d)],'adaptive_repairs':[sum(x['trace']['route']=='repair' for x in rows) for rows in (c,d)],
 'adaptive_judgments':[sum(x['trace']['route']=='detail_judgment' for x in rows) for rows in (c,d)],
 'adaptive_expired_judgments':sum(x['trace']['route']=='detail_judgment' for x in d if x['turn']==9)}
assert result['adaptive_expired_judgments']==0
print(json.dumps(result,indent=2))
