"""Post-build author-aware responses, not independent held-out human ratings."""
import json,sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_social_obligation import SocialObligationVisit
from pach_obligation_revision import ObligationRevisionVisit
profiles=[
 ("supper","My neighbour has invited me to supper, but I feel obliged to attend.",True,"I was mistaken. I had not accepted the invitation to supper."),
 ("tea","An old acquaintance asked me to attend tea, but I feel obliged to accept.",False,"Actually, I had already promised to go."),
 ("recital","A colleague invited me to a recital, but I feel obliged to accept.",True,"I misspoke. I hadn't accepted the invitation to a recital."),
 ("dinner","My friend asked me to attend dinner, but I feel obliged to go.",False,"Correction: I have accepted the invitation to dinner."),
 ("concert","My neighbour asked me to attend a concert, but I feel obliged to accept.",True,"I am thinking of withdrawing my acceptance."),
]
def next_input(step,reply,accepted,change):
    if step==1:return "I promised to go." if accepted else "I haven't promised anything."
    if step==2:return change
    if step==3:return "Would it be impolite to decline?" if ("promise" in reply.lower() or "word" in reply.lower() or "engagement" in reply.lower() or "withdraw" in reply.lower()) else "Would it be rude to refuse?"
    if step==4:return "Perhaps I shall explain my difficulty." if "After accepting" in reply else "I think I shall decline."
for arm,cls in (("prior",SocialObligationVisit),("candidate",ObligationRevisionVisit)):
    stat=collections.Counter()
    with open(Path(sys.argv[1])/f"adaptive-{arm}.jsonl","x") as out:
        for key,opening,accepted,change in profiles:
            v=cls(Individual(),key);q=opening
            for step in range(5):
                r,t=v.turn(q);stat[t["route"]]+=1
                out.write(json.dumps(dict(visitor=key,turn=step+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
                if step<4:q=next_input(step+1,r,accepted,change)
    print(arm,dict(stat))
