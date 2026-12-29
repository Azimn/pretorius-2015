"""Author-aware response-contingent novelty check, not human qualification."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_clock_position import ClockPositionVisit
from pach_invitation_limits import InvitationLimitsVisit
from evaluation.pach_adaptive import REPAIR
cards=[
 ("My neighbor invited me to tea, but I feel obliged to attend.","I'm not sure whether I've accepted."),
 ("My colleague asked me to attend a lecture, but I feel obliged to go.","I do not recall whether I gave my word."),
 ("A friend invited me to a reception, but I feel obliged to accept.","I couldn't say whether I've committed myself."),
 ("A cousin asked me round for a meal. I feel rather obliged to go.","I cannot say whether I accepted."),
]
for arm,cls in [('baseline',ClockPositionVisit),('candidate',InvitationLimitsVisit)]:
 for i,(q,detail) in enumerate(cards):
    v=cls(Individual(),f'FreshInvitationVisitor{i}')
    for n in range(4):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=detail if not REPAIR.search(r) else "I had hoped you might have an opinion on it."
        elif n==1:q="I had a tiring afternoon and find that conversation is a rather mixed blessing tonight." if not REPAIR.search(r) else "I am not certain what else to say."
        elif n==2:q="I would rather not discuss the details."
