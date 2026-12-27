import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinion_acknowledgment import OpinionAcknowledgmentVisit
cls=OpinionAcknowledgmentVisit
if sys.argv[1]=="candidate":
 from pach_opinion_request import OpinionRequestVisit
 cls=OpinionRequestVisit
for i,(q,topic,follow) in enumerate([
 ("How do you regard a repaired clock?","a repaired clock","Why do you say that?"),
 ("May I ask your opinion of a haunted instrument?","a haunted instrument","Why do you say that?"),
 ("What are your thoughts on evidence from a rival?","evidence from a rival","I see your point."),
 ("What is your take on a pupil overtaking his teacher?","a pupil overtaking his teacher","I disagree."),
 ("May I ask your opinion of a maker who demands gratitude?","a maker who demands gratitude","I disagree."),
 ("How do you regard a beautiful inaccurate diagram?","a beautiful inaccurate diagram","Why do you say that?"),
 ("What are your thoughts on writing in the margins?","writing in the margins","I disagree."),
 ("What is your take on a single good lamp in a large room?","a single good lamp in a large room","Why do you say that?")]):
 v=cls(Individual(),f"adaptive-{i}")
 for j in range(4):
  r,t=v.turn(q);print(json.dumps(dict(visitor=i,turn=j+1,input=q,reply=r,trace=t)))
  if j==0:q=follow if t["route"]=="opinion500" else "What do you think of "+topic+"?"
  elif j==1:q="I see your point." if t["route"]=="opinion500" else "Good evening."
  elif j==2:q="Good evening."
