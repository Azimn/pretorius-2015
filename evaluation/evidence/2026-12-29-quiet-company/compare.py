import json
from pathlib import Path
p=Path(__file__).parent
def read(name):
    rows=[json.loads(l) for l in (p/name).read_text().splitlines()]
    for r in rows:
        r.pop("mode",None);r["trace"].pop("elapsed_ms",None)
    return rows
a,b=read("before.jsonl"),read("after.jsonl")
assert len(a)==len(b)
delta=[]
for x,y in zip(a,b):
    assert (x['visitor'],x['input'],x['turn'])==(y['visitor'],y['input'],y['turn'])
    if x!=y:delta.append(dict(visitor=y['visitor'],turn=y['turn'],input=y['input'],before=x['reply'],after=y['reply'],before_route=x['trace']['route'],after_route=y['trace']['route'],trace_difference=[k for k in set(x['trace'])|set(y['trace']) if x['trace'].get(k)!=y['trace'].get(k)]))
assert sum(x['after_route']=='quiet_company_opening' for x in delta)==16
assert sum(x['after_route']=='quiet_company_decline' for x in delta)==12
assert all(not x['visitor'].startswith('negative') for x in delta)
assert all(x['turn']==1 or x['after_route']!='quiet_company_decline' for x in delta if x['visitor'].startswith('expiry'))
assert all(x['reply']==y['reply'] for x,y in zip(a,b) if y['turn']>2 and y['visitor'].startswith('quiet'))
print(json.dumps(dict(turns=len(a),equal_rows=len(a)-len(delta),changes=delta),indent=2))
