import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_reassess_repeat import ReassessRepeatVisit
if sys.argv[1]=='candidate':
 from pach_source_status import SourceStatusVisit as cls
else: cls=ReassessRepeatVisit
for name,turns in json.loads((p/'cases.json').read_text()).items():
 v=cls(Individual(),name)
 for q in turns:
  r,t=v.turn(q);t.pop('elapsed_ms',None)
  print(json.dumps(dict(case=name,turn=len(v.history),input=q,reply=r,trace=t)))
