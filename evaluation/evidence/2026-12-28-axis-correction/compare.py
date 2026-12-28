import collections,json,pathlib
p=pathlib.Path(__file__).parent
def load(n):return [json.loads(x) for x in (p/(n+'.jsonl')).read_text().splitlines()]
a,b,c=map(load,('before','after','cli'))
assert len(a)==len(b)==len(c)==1584
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert len(changes)==48
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
assert all(x['trace']['route']=='repair' and y['case'].endswith('-positive') and y['trace']['route'].startswith('axis_correction') for x,y in changes)
assert all(not y['trace'][k] for x,y in changes for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved','independence_verified'))
for x,y in changes:
 t=y['trace']
 assert (t['prior_basis']==t['dispute_basis']) if t['corrected_axis']=='relation' else (t['prior_relation']==t['source_relation'])
m=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),targeted=len(changes),changes=dict(collections.Counter(y['trace']['route'] for x,y in changes)),cli_equal=len(c))
(p/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(m)
for x,y in changes[:4]:print(x['input'], '\n before:',x['reply'],'\n after:',y['reply'])
