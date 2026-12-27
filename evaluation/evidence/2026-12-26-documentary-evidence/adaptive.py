import collections,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_scientific_attribution import ScientificAttributionVisit
from pach_documentary_evidence import DocumentaryEvidenceVisit
profiles=[
 ("ink","The ink darkened.","My journal records that the ink darkened.","It is a copy of my account."),
 ("shutter","The shutter turned.","The laboratory register states that the shutter did not turn.","It records an earlier trial."),
 ("foil","The foil curled under a weight.","My notebook records that the foil did not curl without a weight.","It records an earlier trial."),
 ("vane","The vane moved.","My notebook records that the vane moved.","I do not know who wrote it."),
 ("ledger","The spring held.","The ledger says the spring held.","It records an earlier trial."),
]
for arm,cls in (("prior",ScientificAttributionVisit),("candidate",DocumentaryEvidenceVisit)):
 count=collections.Counter()
 with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
  for name,q,doc,basis in profiles:
   v=cls(Individual(),name)
   for i in range(5):
    r,t=v.turn(q);count[t["route"]]+=1
    f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
    if i==0:q=doc
    elif i==1:q=basis if "record" in r.lower() or "entry" in r.lower() else "Does that prove it?"
    elif i==2:q="Does that prove it?" if "prove" not in r.lower() else "What would you try next?"
    elif i==3:q="What would you try next?"
 print(arm,dict(count))
