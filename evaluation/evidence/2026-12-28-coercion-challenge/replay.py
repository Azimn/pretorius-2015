import pathlib,json,sys
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P.parents[2]))
from pach import Individual
from pach_ordinary_reason import OrdinaryReasonVisit
cls=OrdinaryReasonVisit
if sys.argv[1]=='candidate':
 from pach_coercion_challenge import CoercionChallengeVisit as cls
for name,turns in json.loads((P/'cases.json').read_text()).items():
 v=cls(Individual(),name)
 for q in turns:
  r,t=v.turn(q);t.pop('elapsed_ms',None)
  print(json.dumps(dict(case=name,turn=len(v.history),input=q,reply=r,trace=t)))
