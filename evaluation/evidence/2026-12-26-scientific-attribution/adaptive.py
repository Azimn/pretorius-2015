"""Frozen response-contingent probes; no independent human ratings."""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_notice_servant import NoticeServantVisit
from pach_scientific_attribution import ScientificAttributionVisit
profiles=[
 ("clasp","The clasp held.","My assistant says the clasp held.","He was repeating my account."),
 ("paper","The paper curled.","My assistant says the paper did not curl.","He made a separate observation."),
 ("pointer","The pointer moved.","The laboratory assistant reports that the pointer moved.","He made a separate observation."),
 ("mirror","The mirror darkened.","My assistant says the mirror darkened.","I do not know whether he saw it."),
 ("hinge","The hinge stopped.","My colleague reports that the hinge stopped.","He made a separate observation."),
]
for arm,cls in (("prior",NoticeServantVisit),("candidate",ScientificAttributionVisit)):
 count=collections.Counter()
 with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
  for name,q,report,basis in profiles:
   v=cls(Individual(),name)
   for i in range(5):
    r,t=v.turn(q);count[t["route"]]+=1
    f.write(json.dumps(dict(visitor=name,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
    if i==0:q=report
    elif i==1:q=basis if "account" in r.lower() or "observ" in r.lower() else "Does that prove it?"
    elif i==2:q="Does that prove it?" if "proved" not in r.lower() else "What would you try next?"
    elif i==3:q="What would you try next?"
 print(arm,dict(count))
