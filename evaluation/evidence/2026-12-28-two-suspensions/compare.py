import json,collections,pathlib
p=pathlib.Path(__file__).parent
a,b,c=[[json.loads(x) for x in (p/f).read_text().splitlines()] for f in ('before.jsonl','after.jsonl','cli.jsonl')]
assert len(a)==len(b)==len(c)==3552
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
k=collections.Counter((x['trace']['route'],y['trace']['route']) for x,y in changes)
assert k=={('repair','earlier_testimony_reentry'):24,('repair','earlier_testimony_status'):12,('repair','repair'):12}
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
assert all(y['case'].endswith(('-earlier','-repeat')) for x,y in changes)
assert all(not y['trace'][k] for x,y in changes if y['trace']['route']!='repair' for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred'))
adapt=[json.loads(s) for s in (p/'adaptive-results.jsonl').read_text().splitlines()]
r=dict(matched_turns=len(a),visits=len({x['case'] for x in b}),exact_rows=len(a)-len(changes),repair_replacements=36,generic_repair_wording_changes=12,negative_or_latest_unchanged_visits=48,cli_equal=len(c),adaptive_before=sum(v['complete'] for v in adapt if v['arm']=='HabitReleaseCustodyVisit'),adaptive_after=sum(v['complete'] for v in adapt if v['arm']=='TwoSuspensionsVisit'),adaptive_per_arm=6)
(p/'metrics.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
