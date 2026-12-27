"""Fresh response-contingent visitors; authored after implementation."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_claim_structure import ClaimStructureVisit
from pach_claim_source import ClaimSourceVisit
from test_pach_opinion_challenge import CASES
from test_pach_counterexample import CLAIMS
sources=["I observed it with my own eyes.","I found it in the notebook.","A witness told me.","I don't know who first reported it.","I heard it from the housekeeper.","I was there when they brought it in."]
cls=ClaimSourceVisit if sys.argv[1]=="candidate" else ClaimStructureVisit
for i,((topic,_,objection),claim,source) in enumerate(zip(CASES,CLAIMS,sources)):
 v=cls(Individual(),f"fresh-{i}")
 q="What do you think of "+BANK[topic].topic+"?"
 for n in range(7):
  r,t=v.turn(q)
  print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
  if n==0:q="Why?"
  elif n==1:q=objection
  elif n==2:q="What would convince you?"
  elif n==3:q=claim
  elif n==4:q=source
  elif n==5:q="Very well, we shall leave it there." if t["route"]=="claim_source" else "I was telling you how I knew."
