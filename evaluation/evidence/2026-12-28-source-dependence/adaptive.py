"""Response-contingent visitor scripts, development only, not independent human ratings."""
import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_competing_reports import CompetingReportsVisit
from pach_source_dependence import SourceDependenceVisit
old=json.loads((p.parent/'2026-12-28-competing-reports/cases.json').read_text())
variants=('The second account was copied from the first.','The witnesses made separate observations.','I cannot establish whether the witnesses observed independently.','The latter witness merely copied the earlier one.','Both observers worked on their own.','I cannot tell whether the accounts are independent.')
out=[]
for i,q in enumerate(variants):
 for cls in (CompetingReportsVisit,SourceDependenceVisit):
  v=cls(Individual(),f'visitor-{i}');rows=[]
  def turn(s):
   r,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=r,trace=t));return t['route']
  for s in old[f'{i}-report-assessment-positive-0'][:-2]:turn(s)
  route=turn(q)
  if route=='source_relationship':turn('Have you established independent observations?')
  else:turn('I mean, are they independent?')
  turn('What do you think of gin before breakfast?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(o['visitor'],o['arm'],[r['trace']['route'] for r in o['rows'][-3:]]) for o in out])
