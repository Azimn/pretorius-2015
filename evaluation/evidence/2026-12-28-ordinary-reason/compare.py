import collections,json,pathlib
p=pathlib.Path(__file__).resolve().parent
def load(f):return [json.loads(x) for x in (p/f).read_text().splitlines()]
a,b,c=map(load,('before.jsonl','after.jsonl','cli.jsonl'))
exp=json.loads((p/'expected.json').read_text());assert len(a)==len(b)==len(c)
for row in c:row['trace'].pop('elapsed_ms',None)
assert all(x['case']==y['visitor'] and x['turn']==y['turn'] and x['input']==y['input'] and x['reply']==y['reply'] and x['trace']==y['trace'] for x,y in zip(b,c))
pairs=collections.Counter((x['trace']['route'],y['trace']['route']) for x,y in zip(a,b) if x!=y)
assert all(x==y for x,y in zip(a,b) if exp[x['case']]['topic'] is None)
fresh=load('fresh-results.jsonl')
summary=dict(visits=len(exp),turns=len(a),unchanged=sum(x==y for x,y in zip(a,b)),control_visits=sum(v['topic'] is None for v in exp.values()),route_changes={'->'.join(pair):n for pair,n in pairs.items()},cli_parity=len(c),residual_calls=sum(r['trace']['calls'] for r in a+b),fresh={m:sum(r['exact_reason'] for r in fresh if r['mode']==m) for m in ('baseline','candidate')})
assert summary['route_changes']['repair->opinion_reason']==120
print(json.dumps(summary,indent=2))
