"""New response-contingent visits written after implementation; not used for tuning."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_counterexample import CounterexampleVisit
from pach_claim_structure import ClaimStructureVisit
from test_pach_opinion_challenge import CASES
claims=[
"The benefactor saw the phenomenon himself.",
"The repeat experiment yielded the contrary outcome.",
"The boy spotted a flaw before the trial.",
"A second independent observer obtained identical numbers.",
"He declined the invitation but stayed in his rooms.",
"We brought the equipment to the summit without incident.",
]
cls=ClaimStructureVisit if sys.argv[1]=="candidate" else CounterexampleVisit
for i,((topic,_,objection),claim) in enumerate(zip(CASES,claims)):
 v=cls(Individual(),f"fresh-{i}")
 q="What do you think of "+BANK[topic].topic+"?"
 for n in range(6):
  r,t=v.turn(q)
  print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
  if n==0:q="Why?"
  elif n==1:q=objection
  elif n==2:q="What would convince you?"
  elif n==3:q=claim
  elif n==4:q="What do you think of gin before breakfast?" if t["route"]=="structured_claim" else "I was telling you what happened."
