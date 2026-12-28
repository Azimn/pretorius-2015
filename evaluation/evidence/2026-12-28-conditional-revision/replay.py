import json,sys,pathlib
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_inspection_followup import InspectionFollowupVisit
if sys.argv[1]=='candidate':
 from pach_conditional_revision import ConditionalRevisionVisit
 cls=ConditionalRevisionVisit
else:cls=InspectionFollowupVisit
for name,turns in json.loads((p/'cases.json').read_text()).items():
 v=cls(Individual(),name)
 for q in turns:
  r,t=v.turn(q)
  print(json.dumps(dict(case=name,turn=len(v.history),input=q,reply=r,trace=t)))
