import json,collections,pathlib
p=pathlib.Path(__file__).parent
a,b=[[json.loads(x) for x in (p/(n+'.jsonl')).read_text().splitlines()] for n in ('baseline','candidate')]
assert len(a)==len(b)
def norm(row):
 return {**row,'trace':{k:v for k,v in row['trace'].items() if k!='elapsed_ms'}}
changed=[]
for x,y in zip(a,b):
 if norm(x)==norm(y):continue
 changed.append([y['case'],y['turn'],x['trace']['route'],y['trace']['route']])
 if y['trace']['route']=='conditional_revision':
  assert x['trace']['route']=='repair'
  assert all(y['trace'][k] is False for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'))
d={'turns_per_arm':len(a),'repairs':[sum(x['trace']['route']=='repair' for x in z) for z in (a,b)],'exact':len(a)-len(changed),'revision_kinds':dict(collections.Counter(x['trace']['revision_kind'] for x in b if x['trace']['route']=='conditional_revision')),'calls':[sum(x['trace']['calls'] for x in z) for z in (a,b)],'changed':changed}
(p/'metrics.json').write_text(json.dumps(d,indent=2)+'\n')
print({k:v for k,v in d.items() if k!='changed'})
