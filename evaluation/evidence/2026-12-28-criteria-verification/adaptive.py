"""Author-aware response-contingent visits with new surface wording, not human ratings."""
import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_reopened_testimony import ReopenedTestimonyVisit
from pach_criteria_verification import CriteriaVerificationVisit
old=json.loads((p.parent/'2026-12-28-reopened-testimony/cases.json').read_text())
plans=[
 ('0-relation-first-corrected','How would you test that?','Have you established which account is correct?'),
 ('1-basis-first-pair','What would settle the question?','Have we actually found out who is right?'),
 ('2-relation-first-verified','What would count as proof?','Have you established which account is correct?'),
 ('3-basis-first-corrected','How would you test that?','Did you determine which witness was right?'),
 ('4-relation-first-pair','What sort of proof would satisfy you?','Have you established which account is correct?'),
 ('5-basis-first-verified','What would settle the question?','Have you established which account is correct?'),
]
out=[]
for i,(name,ask,verification) in enumerate(plans):
 for cls in (ReopenedTestimonyVisit,CriteriaVerificationVisit):
  v=cls(Individual(),f'adaptive-{i}');rows=[]
  def turn(s):
   a,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=a,trace=t));return t['route'],a
  for q in old[name+'-threshold'][:-2]:turn(q)
  route,a=turn(ask)
  if route=='reopened_testimony_threshold':
   # Asked what would satisfy him; now distinguish actual verification from criteria.
   mode,reply=turn(verification)
   if mode=='criteria_then_verification':turn('What do you think of music while one works?')
   else:turn('I meant whether either account has been demonstrated.')
  else:
   mode,reply=turn('I mean what would count as proof of the testimony?')
  # Independent next topic, same actor, no inheritance of previous question.
  turn('What do you think of a repaired clock?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(x['visitor'],x['arm'],[t['trace']['route'] for t in x['rows'][-4:]]) for x in out])
