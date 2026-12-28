"""Fresh response-contingent development visits; not human judgment."""
import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_observation_dispute import ObservationDisputeVisit
from pach_two_axis_testimony import TwoAxisTestimonyVisit
old=json.loads((p.parent/'2026-12-28-competing-reports/cases.json').read_text())
pairs=[
 ('The witnesses made separate observations.','The accounts disagree about the interpretation, not the observation.'),
 ('The observations themselves differ.','Both accounts came from the same notebook.'),
 ('I cannot establish whether the witnesses observed independently.','It is unclear whether they saw different things or drew different conclusions.'),
 ('The witnesses made separate observations.','They saw the same result but understood it quite differently.'),
 ('The observations themselves differ.','One copied the other, I believe.'),
 ('Both accounts came from the same notebook.','They cannot agree on what was seen.')]
out=[]
for i,(first,second) in enumerate(pairs):
 for cls in (ObservationDisputeVisit,TwoAxisTestimonyVisit):
  v=cls(Individual(),f'visitor-{i}');rows=[]
  def turn(s):
   r,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=r,trace=t));return t['route']
  for s in old[f'{i}-report-assessment-positive-0'][:-2]:turn(s)
  turn(first)
  if turn(second)=='two_axis_testimony':turn('Have you established which account is correct?')
  else:turn('Then what would you investigate?')
  turn('What do you think of gin before breakfast?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(o['visitor'],o['arm'],[r['trace']['route'] for r in o['rows'][-3:]]) for o in out])
