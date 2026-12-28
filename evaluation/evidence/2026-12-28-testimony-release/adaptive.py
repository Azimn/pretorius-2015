import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_axis_correction import AxisCorrectionVisit
from pach_testimony_release import TestimonyReleaseVisit
old=json.loads((p.parent/'2026-12-28-axis-correction/cases.json').read_text())
qs=['Can we leave this inquiry open?',"Let's put the matter aside for the moment.","I would prefer to leave this undecided.",
    "Enough of the witnesses for tonight.","Perhaps we ought to turn to something less tedious.","I am not prepared to pursue the question any further."]
out=[]
for i,q in enumerate(qs):
 for cls in (AxisCorrectionVisit,TestimonyReleaseVisit):
  v=cls(Individual(),f'fresh-{i}');rows=[]
  def turn(s):
   r,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=r,trace=t));return t['route']
  for s in old[f'{i}-basis-first-{i%2}-positive'][:-2]:turn(s)
  route=turn(q)
  turn('What do you think of gin before breakfast?' if route=='testimony_release' else 'What do you want me to explain?')
  turn('What do you think of a generous patron?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(o['visitor'],o['arm'],[r['trace']['route'] for r in o['rows'][-3:]]) for o in out])
