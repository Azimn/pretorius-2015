import json,sys,pathlib
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_inspection_followup import InspectionFollowupVisit
from pach_conditional_revision import ConditionalRevisionVisit
cls=ConditionalRevisionVisit if sys.argv[1]=='candidate' else InspectionFollowupVisit
cases=json.loads((p/'cases.json').read_text())
for i in range(6):
 v=cls(Individual(),f'adaptive-{i}')
 def turn(q):
  r,t=v.turn(q);print(json.dumps(dict(visitor=i,turn=len(v.history),input=q,reply=r,trace=t)));return r,t
 for q in cases[f'{i}-'+('report','negative','unknown')[i%3]+'-revise'][:-1]:r,t=turn(q)
 if t['route']=='inspection_followup':
  q='Would that change your view?' if t['finding_kind']!='unresolved_inspection' else 'Let us leave the matter unresolved.'
 else:q='I was answering your question.'
 r,t=turn(q)
 if t['route']=='conditional_revision':
  q='What do you think of a perfectly obedient experiment?' if i!=1 else 'What do you think of a discovery named for its sponsor?'
 else:q='I was asking whether that evidence changes your mind.'
 turn(q)
