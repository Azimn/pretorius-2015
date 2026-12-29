import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_criteria_verification import CriteriaVerificationVisit
if sys.argv[1]=='candidate':
 from pach_habit_release_custody import HabitReleaseCustodyVisit as cls
else:cls=CriteriaVerificationVisit
for name,turns in json.loads((p/'cases.json').read_text()).items():
 v=cls(Individual(),name)
 for q in turns:
  r,t=v.turn(q);t.pop('elapsed_ms',None)
  print(json.dumps(dict(case=name,turn=len(v.history),input=q,reply=r,trace=t)))
