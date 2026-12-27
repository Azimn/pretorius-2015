import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_motive_undecided import MotiveUndecidedVisit
cls=MotiveUndecidedVisit
if sys.argv[1]=="candidate":
 from pach_opinion_acknowledgment import OpinionAcknowledgmentVisit
 cls=OpinionAcknowledgmentVisit
for i,(topic,ack,follow) in enumerate([
 ("mistaking precision for accuracy","I see what you mean.","Why do you say that?"),
 ("a repaired clock","That is a fair distinction.","Why do you say that?"),
 ("a beautiful inaccurate diagram","I hadn't thought of it that way.","Why do you say that?"),
 ("a guest who knows when to go","I see your point.","What do you think of applause before the end?"),
 ("an elegant refusal","That is a fair distinction.","I disagree."),
 ("a haunted instrument","I hadn't thought of it that way.","Why do you say that?")]):
 v=cls(Individual(),f"adaptive-{i}");q="What do you think of "+topic+"?"
 for j in range(4):
  r,t=v.turn(q);print(json.dumps(dict(visitor=i,turn=j+1,input=q,reply=r,trace=t)))
  if j==0:q=ack if t["route"]=="opinion500" else "Could you explain?"
  elif j==1:q=follow if t["route"]!="repair" else "I was agreeing with you."
  elif j==2:q="Good evening." if t["route"]!="repair" else "Never mind."
