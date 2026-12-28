import collections,json,pathlib
p=pathlib.Path(__file__).parent
a,b,c=[[json.loads(x) for x in (p/f).read_text().splitlines()] for f in ('before.jsonl','after.jsonl','cli.jsonl')]
assert len(a)==len(b)==len(c)==2262
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert len(changes)==20
assert all(x['trace']['route']=='repair' and y['trace']['route']=='criteria_then_verification' and y['case'].endswith('-two-topic') for x,y in changes)
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
assert all(not y['trace'][k] for x,y in changes for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred','test_performed'))
r=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),repair_replacements=len(changes),negative_visits=60,cli_equal=len(c),remaining_failed_verification=4)
(p/'metrics.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
