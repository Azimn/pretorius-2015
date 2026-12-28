import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_testimony_reentry import TestimonyReentryVisit
from pach_reopened_testimony import ReopenedTestimonyVisit
old=json.loads((p/'cases.json').read_text())
# Separate response-contingent visits. Choose a followup after an actual reply.
qs=[
 ('0-relation-first-corrected','Have you established which account is correct?'),
 ('1-basis-first-verified','How would you test that?'),
 ('2-relation-first-pair','What could actually settle it?'),
 ('4-relation-first-verified','Have we found out which witness is right yet?'),
 ('5-basis-first-corrected','What would count as proof?'),
 ('3-basis-first-pair','So what evidence would convince you?'),
]
out=[]
for i,(name,q) in enumerate(qs):
 for cls in (TestimonyReentryVisit,ReopenedTestimonyVisit):
  v=cls(Individual(),f'fresh-{i}');rows=[]
  def turn(s):
   r,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=r,trace=t));return t['route']
  for s in old[name+'-threshold'][:-2]:turn(s)
  route=turn(q)
  if route=='reopened_testimony_verification':turn('What would settle the question?')
  elif route=='reopened_testimony_threshold':turn('Have you established which account is correct?')
  else:turn('I mean the testimony we just returned to.')
  turn('What do you think of a repaired clock?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(o['visitor'],o['arm'],[r['trace']['route'] for r in o['rows'][-4:]]) for o in out])
