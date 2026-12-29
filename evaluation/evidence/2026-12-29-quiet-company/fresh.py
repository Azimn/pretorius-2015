"""New author-aware response-contingent visits, not blinded human judgment."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_objection_transfer import ObjectionTransferVisit
from pach_quiet_company import QuietCompanyVisit
from evaluation.pach_adaptive import REPAIR
inputs=(
    "I had a very exhausting evening and would rather sit quietly.",
    "I feel a little weary and would prefer a little quiet.",
    "I have had a rather long morning and don't much feel like talking.",
    "I would appreciate a few minutes of quiet.",
    "I'm quite exhausted and would rather sit quietly.",
    "I could do with a quiet moment.",
    "I'm all talked out after the journey.",
    "I should be glad of your company without conversation.",
)
for label,cls in (("baseline",ObjectionTransferVisit),("candidate",QuietCompanyVisit)):
    for i,opening in enumerate(inputs):
        v=cls(Individual(),f"Fresh{i}")
        q=opening
        for n in range(4):
            reply,trace=v.turn(q);trace.pop("elapsed_ms",None)
            print(json.dumps(dict(arm=label,visitor=i,turn=n+1,input=q,reply=reply,trace=trace)))
            if n==0:q="I don't much wish to explain." if REPAIR.search(reply) else "I would rather not discuss the details."
            elif n==1:q="What do you think of genteel coercion?"
            elif n==2:q="Why?"
