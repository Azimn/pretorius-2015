import json,collections,pathlib
p=pathlib.Path(__file__).parent
def load(n):return [json.loads(x) for x in (p/(n+'.jsonl')).read_text().splitlines()]
a,b,c=load('before'),load('after'),load('cli')
assert [(x['case'],x['turn'],x['input'],x['reply']) for x in b]==[(x['visitor'],x['turn'],x['input'],x['reply']) for x in c]
assert len(a)==len(b) and all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert all(x['trace']['route']=='repair' and y['trace']['route'] in ('repair','reopened_reassessment') for x,y in changes)
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
routes=lambda rows:dict(collections.Counter(x['trace']['route'] for x in rows))
metrics=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),before=routes(a),after=routes(b),new_types=dict(collections.Counter(y['trace']['revision_kind'] for x,y in changes if y['trace']['route']=='reopened_reassessment')),changed_other_rows=sum(y['trace']['route']=='repair' for x,y in changes),adaptive_before=routes(load('adaptive-before')),adaptive_after=routes(load('adaptive-after')),cli_equal=len(c))
(p/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n'); print(json.dumps(metrics))
