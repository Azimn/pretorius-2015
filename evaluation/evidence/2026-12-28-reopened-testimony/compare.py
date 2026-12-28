import collections,json,pathlib
p=pathlib.Path(__file__).parent
a,b,c=[[json.loads(x) for x in (p/f).read_text().splitlines()] for f in ('before.jsonl','after.jsonl','cli.jsonl')]
assert len(a)==len(b)==len(c)==6642
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
hits=[(x,y) for x,y in changes if y['trace']['route'].startswith('reopened_testimony_')]
assert len(changes)==180 and len(hits)==120
assert all(x['trace']['route']=='repair' for x,y in hits)
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
assert all(y['case'].endswith(('-verify','-threshold','-repeat')) for x,y in changes)
assert all(not y['trace'][k] for x,y in hits for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred','test_performed'))
r=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),repair_replacements=len(hits),repeat_wording=len(changes)-len(hits),routes=dict(collections.Counter(y['trace']['route'] for x,y in hits)),cli_equal=len(c))
(p/'metrics.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
