"""Six response-contingent development visits, not blinded human assessment."""
import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_source_dependence import SourceDependenceVisit
from pach_observation_dispute import ObservationDisputeVisit
old=json.loads((p.parent/'2026-12-28-competing-reports/cases.json').read_text())
variants=('They observed the same thing but interpreted it differently.','The witnesses disagree about what they actually saw.','I cannot tell whether the disagreement concerns observation or interpretation.','They saw the same result but understood it quite differently.','They cannot agree on what was seen.','I am unsure if they saw differently or inferred differently.')
out=[]
for i,q in enumerate(variants):
 for cls in (SourceDependenceVisit,ObservationDisputeVisit):
  v=cls(Individual(),f'visitor-{i}');rows=[]
  def turn(s):
   r,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=r,trace=t));return t['route']
  for s in old[f'{i}-report-assessment-positive-0'][:-2]:turn(s)
  route=turn(q)
  if route=='dispute_basis':turn('Have you established which account is correct?')
  else:turn('I mean, is the disagreement about the evidence itself?')
  turn('What do you think of gin before breakfast?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(o['visitor'],o['arm'],[r['trace']['route'] for r in o['rows'][-3:]]) for o in out])
