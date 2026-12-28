import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_testimony_release import TestimonyReleaseVisit
from pach_testimony_reentry import TestimonyReentryVisit
old=json.loads((p/'cases.json').read_text())
qs=[
 ('0-relation-first-corrected','May we return to the accounts concerning the discovery named for its sponsor?'),
 ('1-basis-first-verified','I should like to revisit the testimony about the perfectly obedient experiment.'),
 ('2-basis-first-pair','Could we revisit what the apprentice said?'),
 ('4-relation-first-verified','Can we go back to the question of genteel coercion?'),
 ('5-basis-first-corrected','I wanted to pick up that old question about the tower.'),
 ('0-basis-first-verified','Perhaps we should revisit those witnesses.'),
]
out=[]
for i,(name,q) in enumerate(qs):
 for cls in (TestimonyReleaseVisit,TestimonyReentryVisit):
  v=cls(Individual(),f'fresh-{i}');rows=[]
  def turn(s):
   r,t=v.turn(s);t.pop('elapsed_ms',None);rows.append(dict(input=s,reply=r,trace=t));return t['route']
  for s in old[name+'-positive'][:-2]:turn(s)
  route=turn(q)
  turn('Have you established which account is correct?' if route=='testimony_reentry' else 'I meant the witnesses we discussed earlier.')
  turn('What do you think of a repaired clock?')
  out.append(dict(visitor=i,arm=cls.__name__,rows=rows))
(p/'adaptive-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
print([(o['visitor'],o['arm'],[r['trace']['route'] for r in o['rows'][-3:]]) for o in out])
