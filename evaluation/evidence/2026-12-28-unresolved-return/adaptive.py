import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_conditional_revision import ConditionalRevisionVisit
from pach_unresolved_return import UnresolvedReturnVisit
cls=UnresolvedReturnVisit if sys.argv[1]=='candidate' else ConditionalRevisionVisit
cases=json.loads((p/'cases.json').read_text())
for i in range(6):
 v=cls(Individual(),f'visitor-{i}')
 def turn(q):
  r,t=v.turn(q);t.pop('elapsed_ms',None);print(json.dumps(dict(case=i,turn=len(v.history),input=q,reply=r,trace=t)));return r,t
 seq=cases[f'{i}-report']
 for q in seq[:-3]:r,t=turn(q)
 turn('What do you think of gin before breakfast?')
 r,t=turn(seq[-2])
 if t['route']=='unresolved_return':
  q=cases[f'{i}-counter' if i%2 else f'{i}-report'][-1]
 else:q='I meant the question we left unresolved.'
 r,t=turn(q)
 if t['route']=='unresolved_return':turn('What do you think of receiving an uninvited guest?')
 else:turn('Never mind.')
