import json,collections,pathlib
p=pathlib.Path(__file__).parent
s={}
for prefix in ('','transfer-','adaptive-'):
 a,b=([json.loads(x) for x in (p/(prefix+n+'.jsonl')).read_text().splitlines()] for n in ('baseline','candidate'))
 assert len(a)==len(b)
 def norm(x):return {k:v if k!='trace' else {j:w for j,w in v.items() if j!='elapsed_ms'} for k,v in x.items() if k!='mode'}
 s[prefix or 'matched']={'turns_per_arm':len(a),'repairs':[sum(x['trace']['route']=='repair' for x in rows) for rows in (a,b)],'finding':dict(collections.Counter(y['trace']['finding_kind'] for y in b if y['trace']['route']=='inspection_followup')),'exact':sum(norm(x)==norm(y) for x,y in zip(a,b)),'calls':[sum(x['trace']['calls'] for x in rows) for rows in (a,b)]}
 for x,y in zip(a,b):
  if y['trace']['route']=='inspection_followup':
   assert x['trace']['route']=='repair'
   assert all(y['trace'][k] is False for k in ['verified_fact','document_inspected','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred'])
(p/'metrics.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps(s,indent=2))
