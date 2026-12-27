import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_opinion_request import OpinionRequestVisit
cls=OpinionRequestVisit
if sys.argv[1]=='candidate':
 from pach_opinion_precedence import OpinionPrecedenceVisit
 cls=OpinionPrecedenceVisit
for i,q in enumerate(("What are your thoughts on a discovery named for its sponsor?","What is your take on a discovery named for its sponsor?","How do you regard a discovery named for its sponsor?","May I ask your opinion of a discovery named for its sponsor?")):
 v=cls(Individual(),f"v{i}")
 for n in range(4):
  r,t=v.turn(q);print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
  if n==0:q="I see your point." if r==BANK["discovery named for its sponsor"].speech else "I meant a discovery named for its sponsor, not a demanding patron."
  elif n==1:q="Why do you say that?"
  elif n==2:q="What do you think of a patron demanding his name on a discovery?"
