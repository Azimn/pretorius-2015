import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_reassess_repeat import ReassessRepeatVisit
from pach_source_status import SourceStatusVisit
cls=SourceStatusVisit if sys.argv[1]=='candidate' else ReassessRepeatVisit
cases=json.loads((p/'cases.json').read_text())
for i in range(6):
 v=cls(Individual(),f'visitor-{i}')
 def turn(q):
  r,t=v.turn(q);t.pop('elapsed_ms',None);print(json.dumps(dict(case=i,turn=len(v.history),input=q,reply=r,trace=t)));return r,t
 for q in cases[f'{i}-{("report","counter","unknown")[i%3]}-{("direct","ack","repeat")[i//2]}-basis']:r,t=turn(q)
 if t['route']=='source_status':turn('What do you think of receiving an uninvited guest?')
 else:turn('I meant whether you had examined it yourself.')
