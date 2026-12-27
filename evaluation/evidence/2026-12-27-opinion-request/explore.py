import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinion_acknowledgment import OpinionAcknowledgmentVisit
topics=["an elegant explanation","a polished instrument","a pupil overtaking his teacher","a maker who demands gratitude","a villain made charming","keeping a dead friend's letters","respect for holy objects","a beautiful inaccurate diagram","working through supper","a patron demanding his name on a discovery","a single good lamp in a large room","a repaired clock"]
forms=["What are your thoughts on {}?","What is your take on {}?","May I ask your opinion of {}?","How do you regard {}?"]
for i,topic in enumerate(topics):
 v=OpinionAcknowledgmentVisit(Individual(),f"visitor-{i}");q=forms[i%4].format(topic)
 for j in range(3):
  r,t=v.turn(q);print(json.dumps(dict(visitor=i,turn=j+1,input=q,reply=r,trace=t)))
  if j==0:q="I see your point." if t["route"]=="opinion500" else "What do you think of "+topic+"?"
  elif j==1:q="Good evening."
