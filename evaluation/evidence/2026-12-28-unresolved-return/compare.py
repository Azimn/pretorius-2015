import json,pathlib,collections
p=pathlib.Path(__file__).parent
def load(n):return [json.loads(x) for x in (p/(n+'.jsonl')).read_text().splitlines()]
a,b=load('before'),load('after')
assert len(a)==len(b) and all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
routes=lambda rows:dict(collections.Counter(x['trace']['route'] for x in rows))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
new=[y for x,y in changes if y['trace']['route']=='unresolved_return']
assert all(x['trace']['route']=='repair' for x,y in changes)
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
# All negatives except the deliberately valid opening of gap cases retain original reply.
assert all(y['case'].endswith(('-report','-counter','-transfer','-reopen','-gap')) for y in new)
metrics=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),before=routes(a),after=routes(b),new_types=dict(collections.Counter(y['trace']['return_kind'] for y in new)),changed_other_rows=len(changes)-len(new),adaptive_before=routes(load('adaptive-before')),adaptive_after=routes(load('adaptive-after')))
(p/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
print(json.dumps(metrics,indent=2))
