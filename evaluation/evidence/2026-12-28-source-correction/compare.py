import collections,json,pathlib
p=pathlib.Path(__file__).parent
def load(n):return [json.loads(x) for x in (p/(n+'.jsonl')).read_text().splitlines()]
a,b,c=map(load,('before','after','cli'))
assert len(a)==len(b)==len(c)==4052
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert len(changes)==108
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
assert all((x['trace']['route'],y['trace']['route']) in (('correction_repair','source_status'),('repair','evidence_threshold')) and ('-positive-' in y['case'] or '-mixed-' in y['case']) for x,y in changes)
assert all(not y['trace'][k] for x,y in changes for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'))
metrics=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),changes=dict(collections.Counter(x['trace']['route']+' -> '+y['trace']['route'] for x,y in changes)),cli_equal=len(c),before=dict(collections.Counter(x['trace']['route'] for x in a)),after=dict(collections.Counter(x['trace']['route'] for x in b)))
(p/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(metrics)
