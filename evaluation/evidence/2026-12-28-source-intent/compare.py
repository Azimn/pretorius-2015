import collections,json,pathlib
p=pathlib.Path(__file__).parent
def load(n):return [json.loads(x) for x in (p/(n+'.jsonl')).read_text().splitlines()]
a,b,c=map(load,('before','after','cli'))
assert len(a)==len(b)==len(c)==7164
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert all(x['trace']['route']=='repair' and y['trace']['route'] in ('repair','source_status','evidence_threshold') for x,y in changes)
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
routes=lambda rows:dict(collections.Counter(x['trace']['route'] for x in rows))
groups=collections.Counter((y['case'].split('-')[2],y['trace']['route']) for x,y in changes)
metrics=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),before=routes(a),after=routes(b),new_groups={'/'.join(k):v for k,v in groups.items()},cli_equal=len(c),adaptive_before=routes(load('adaptive-before')),adaptive_after=routes(load('adaptive-after')))
(p/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics))
