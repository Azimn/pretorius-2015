import collections,json,pathlib
p=pathlib.Path(__file__).parent
a,b,c=[[json.loads(x) for x in (p/f).read_text().splitlines()] for f in ('before.jsonl','after.jsonl','cli.jsonl')]
assert len(a)==len(b)==len(c)==2309
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
assert all(y['case'].endswith(('-habit','-old')) for x,y in changes)
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
k=collections.Counter((x['trace']['route'],y['trace']['route']) for x,y in changes)
assert k=={('habit','habit'):12,('repair','testimony_reentry'):12,('repair','reopened_testimony_threshold'):12,('repair','criteria_then_verification'):12}
assert all(x['reply']==y['reply'] and y['trace']['testimony_release_custody'] for x,y in changes if x['trace']['route']=='habit')
assert all(not y['trace'][k] for x,y in changes for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred'))
adapt=[json.loads(s) for s in (p/'adaptive-results.jsonl').read_text().splitlines()]
complete=lambda v:any(t['trace']['route']=='criteria_then_verification' for t in v['rows'])
r=dict(matched_turns=len(a),visits=len({x['case'] for x in b}),exact_rows=len(a)-len(changes),unchanged_delivered_release=12,repair_replacements=36,negative_visits=len({x['case'] for x in a if not x['case'].endswith(('-habit','-old'))}),cli_equal=len(c),adaptive_before=sum(complete(v) for v in adapt if v['arm']=='CriteriaVerificationVisit'),adaptive_after=sum(complete(v) for v in adapt if v['arm']=='HabitReleaseCustodyVisit'))
(p/'metrics.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
