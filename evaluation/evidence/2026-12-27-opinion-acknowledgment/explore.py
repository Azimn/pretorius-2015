import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_motive_undecided import MotiveUndecidedVisit
topics=["a polished instrument","negative results","a villain made charming","a single good lamp in a large room","a patron demanding his name on a discovery","keeping a dead friend's letters","working through supper","a repaired clock","a pupil overtaking his teacher","a haunted instrument","writing in the margins","a sample chosen afterward"]
for i,topic in enumerate(topics):
 v=MotiveUndecidedVisit(Individual(),f"visitor{i}")
 q="What do you think of "+topic+"?"
 for j in range(4):
  r,t=v.turn(q);print(json.dumps(dict(visitor=i,turn=j+1,input=q,reply=r,trace=t)))
  if j==0:q=["I see your point.","That is a fair distinction.","I hadn't thought of it that way."][i%3] if t["route"]=="opinion500" else "Could you explain?"
  elif j==1:q="Why do you say that?" if t["route"]!="repair" else "I was agreeing with you."
  elif j==2:q="Good evening."
