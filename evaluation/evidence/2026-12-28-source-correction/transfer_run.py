import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_source_correction import SourceCorrectionVisit
from pach_source_intent import SourceIntentVisit
c=json.loads((p/'cases.json').read_text())
positive=['Are you relying on what I already told you?','Are you depending on what I told you?','Are you basing that on what I told you?','Is that based on my account?']
negative=['I told you the account was not reliable.','I told you that yesterday. Why?','Are you depending on what he told you?','Are you relying on what I told you about the garden?']
rows=[]
for i in range(6):
 for label,qs in (('source',positive),('other',negative)):
  for q in qs:
   for cls in (SourceIntentVisit,SourceCorrectionVisit):
    v=cls(Individual(),str(i))
    for t in c[f'{i}-unknown-positive-0'][:-3]:v.turn(t)
    r,z=v.turn(q)
    rows.append(dict(topic=i,expected=label,configuration=cls.__name__,input=q,reply=r,route=z['route']))
print(json.dumps(rows,indent=2))
