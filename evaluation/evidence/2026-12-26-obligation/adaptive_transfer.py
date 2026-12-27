"""Author-aware response-conditioned transfer: distinct invitations, promise states."""
import json,sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_kindness import KindnessVisit
from pach_social_obligation import SocialObligationVisit
profiles=[
 ("recital","My colleague asked me to attend a recital, but I feel obliged to go.",True),
 ("reception","My neighbour has invited me to a reception, but I feel obliged to attend.",False),
 ("lecture","My friend asked me to attend a lecture, but I feel obliged to accept.",False),
 ("tea","An old acquaintance has invited me to tea, but I feel obliged to attend.",True),
 ("concert","A colleague asked me to attend a concert, but I feel obliged to accept.",True),
 ("supper","My cousin has invited me to supper, but I feel obliged to go.",False),
]
def next_input(step,reply,accepted):
    if step==1:
        if "accept" in reply.lower() or "decline" in reply.lower():
            return "I promised to go." if accepted else "I haven't promised anything."
        return "I would rather stay at home."
    if step==2:
        return "Would it be impolite to decline?" if "promise" in reply.lower() or "refusal" in reply.lower() else "Would a shorter visit be enough?"
    if step==3:
        return "Perhaps I shall explain my difficulty." if accepted else "I shall refuse the invitation."
for label,cls in (("baseline",KindnessVisit),("candidate",SocialObligationVisit)):
    counts=collections.Counter()
    with open(Path(sys.argv[1])/f"adaptive-{label}.jsonl","x") as out:
        for key,opening,accepted in profiles:
            visit=cls(Individual(),key)
            question=opening
            for step in range(4):
                reply,trace=visit.turn(question)
                counts[trace["route"]]+=1
                out.write(json.dumps(dict(visitor=key,turn=step+1,input=question,reply=reply,trace=trace),ensure_ascii=False)+"\n")
                if step<3: question=next_input(step+1,reply,accepted)
    print(label,dict(counts))
