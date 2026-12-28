import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_two_axis_testimony import TwoAxisTestimonyVisit
from pach_axis_correction import AxisCorrectionVisit
old=json.loads((p.parent/'2026-12-28-two-axis-testimony/cases.json').read_text())
qs=['Correction: Each witness examined the apparatus separately.','Actually, the witnesses disagree about what they actually saw.','Correction: I do not know whether one account was copied from the other.',
    'Actually, the second witness merely repeated the first.','No, that is not what they saw.','On second thought, I cannot tell whether those accounts are independent.']
out=[]
for i,q in enumerate(qs):
 for cls in (TwoAxisTestimonyVisit,AxisCorrectionVisit):
  v=cls(Individual(),f'fresh-{i}');rows=[]
  def turn(s):
   r,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=r,trace=t));return t['route']
  for s in old[f'{i}-counter-source-positive-basis-first'][:-2]:turn(s)
  route=turn(q)
  turn('Have you established which account is correct?' if route=='axis_correction' else 'Then what would you investigate?')
  turn('What do you think of gin before breakfast?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(o['visitor'],o['arm'],[r['trace']['route'] for r in o['rows'][-3:]]) for o in out])
