import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_reopened_ack import ReopenedAckVisit
from pach_reassess_repeat import ReassessRepeatVisit
cls=ReassessRepeatVisit if sys.argv[1]=='candidate' else ReopenedAckVisit
cases=json.loads((p/'cases.json').read_text())
for i in range(6):
 v=cls(Individual(),f'visitor-{i}')
 def turn(q):
  r,t=v.turn(q);t.pop('elapsed_ms',None);print(json.dumps(dict(case=i,turn=len(v.history),input=q,reply=r,trace=t)));return r,t
 for q in cases[f'{i}-counter-ack-repeat' if i%2 else f'{i}-report-direct-repeat']:r,t=turn(q)
 if t['route']=='reassess_repeat':turn('What do you think of receiving an uninvited guest?')
 else:turn('I meant your opinion of the evidence.')
