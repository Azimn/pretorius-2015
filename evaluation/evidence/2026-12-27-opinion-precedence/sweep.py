"""Exhaustive known-bank coverage audit, not held-out validation."""
import json,sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_opinion_precedence import OpinionPrecedenceVisit
from pach_opinion_request import OpinionRequestVisit
forms=["What are your thoughts on {}?","What is your take on {}?","May I ask your opinion of {}?","How do you regard {}?"]
results={}
raw=open(sys.argv[1],"x")
for label,cls in [("baseline",OpinionRequestVisit),("candidate",OpinionPrecedenceVisit)]:
 counts=collections.Counter(); groups=collections.defaultdict(collections.Counter); misses=[]
 for card in BANK.values():
  for j,form in enumerate(forms):
   q=form.format(card.topic)
   v=cls(Individual(),f"sweep-{j}")
   r,t=v.turn(q)
   raw.write(json.dumps(dict(arm=label,card=card.id,input=q,reply=r,trace=t))+"\n")
   exact=r==card.speech
   counts["attempt"]+=1;groups[card.group]["attempt"]+=1
   counts["exact"]+=exact;groups[card.group]["exact"]+=exact
   counts["calls"]+=t["calls"]
   counts[t["route"]]+=1
   if not exact and label=="candidate":
    misses.append({"card":card.id,"input":q,"reply":r,"route":t["route"],"retrieved":t["retrieved"]})
 results[label]={"counts":dict(counts),"groups":{k:dict(v) for k,v in sorted(groups.items())},"candidate_misses":misses}
print(json.dumps(results,indent=2))
