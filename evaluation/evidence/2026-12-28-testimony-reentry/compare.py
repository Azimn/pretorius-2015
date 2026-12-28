import collections,json,pathlib
p=pathlib.Path(__file__).parent
def load(n):return [json.loads(x) for x in (p/(n+'.jsonl')).read_text().splitlines()]
a,b,c=map(load,('before','after','cli'))
assert len(a)==len(b)==len(c)==6570
assert all((x['case'],x['turn'],x['input'],x['reply'])==(y['visitor'],y['turn'],y['input'],y['reply']) for x,y in zip(b,c))
assert all((x['case'],x['turn'],x['input'])==(y['case'],y['turn'],y['input']) for x,y in zip(a,b))
changes=[(x,y) for x,y in zip(a,b) if x!=y]
hits=[(x,y) for x,y in changes if y['trace']['route']=='testimony_reentry']
assert len(changes)==90 and len(hits)==60
assert all(x['trace']['calls']==y['trace']['calls']==0 for x,y in zip(a,b))
latest={};released={}
for y in b:
 t=y['trace'];case=y['case'];route=t['route']
 if route in ('two_axis_testimony','axis_correction','axis_correction_verification'):
  latest[case]=(t['source_relation'],t['dispute_basis'])
 if route=='testimony_release':released[case]=t['topic']
 if route=='testimony_reentry':
  assert latest[case]==(t['source_relation'],t['dispute_basis']) and released[case]==t['topic']
for x,y in hits:
 assert x['trace']['route']=='repair' and y['case'].endswith(('-positive','-repeat'))
 assert all(not y['trace'][k] for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved','independence_verified'))
assert all(y['case'].endswith('-repeat') and x['trace']==y['trace'] and y['trace']['route']=='repair' for x,y in changes if (x,y) not in hits)
m=dict(matched_turns=len(a),exact_rows=len(a)-len(changes),targeted=len(hits),positive=sum(y['case'].endswith('-positive') for x,y in hits),repeat_first=sum(y['case'].endswith('-repeat') for x,y in hits),repeat_wording=len(changes)-len(hits),cli_equal=len(c))
(p/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(m)
for x,y in hits[:4]:print(y['case'],x['reply'],'=>',y['reply'])
