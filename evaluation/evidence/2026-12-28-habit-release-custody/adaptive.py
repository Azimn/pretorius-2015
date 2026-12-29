"""Author-aware response-contingent probes, not independent human ratings."""
import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_testimony_release import is_release
from pach_criteria_verification import CriteriaVerificationVisit
from pach_habit_release_custody import HabitReleaseCustodyVisit
old=json.loads((p.parent/'2026-12-28-reopened-testimony/cases.json').read_text())
plans=['0-basis-first-pair','1-relation-first-corrected','2-basis-first-verified','3-relation-first-pair','4-basis-first-corrected','5-relation-first-verified']
rows=[]
for i,name in enumerate(plans):
 for cls in (CriteriaVerificationVisit,HabitReleaseCustodyVisit):
  v=cls(Individual(),f'adaptive-{i}');trace=[]
  def turn(q):
   a,t=v.turn(q);t.pop('elapsed_ms',None);trace.append(dict(input=q,reply=a,trace=t));return t['route']
  base=old[name+'-threshold'][:-2]
  # Stop after paired or corrected testimony. Continue only after public release.
  k=max(j for j,q in enumerate(base) if is_release(q))
  for q in base[:k]:turn(q)
  close=turn("Let's talk about something else.")
  if close=='habit':
   turn('What do you think of a repaired clock?')
   # Use exact topic of underlying original case rather than asking the model to invent one.
   reopen=next(q for q in base[k+1:] if q.startswith(('May we return','I should like to')))
   mode=turn(reopen)
   if mode=='testimony_reentry':
    turn('How would you test that?');turn('Have you established which account is correct?')
   else:turn('I mean the two accounts.')
  turn('What do you think of gin before breakfast?')
  rows.append(dict(visitor=i,arm=cls.__name__,rows=trace))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in rows)+'\n')
print([(x['visitor'],x['arm'],[t['trace']['route'] for t in x['rows'][-5:]]) for x in rows])
