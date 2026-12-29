"""Independent wording from authored fixture, author-aware response contingent visits."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_discovery_judgment import DiscoveryJudgmentVisit
from pach_clock_position import ClockPositionVisit
from evaluation.pach_adaptive import REPAIR
cards=[
 ("My wall clock stops whenever I move it onto a particular shelf. On the mantel it works perfectly.","It stops within a minute. The shelf appears level to my eye.","I tried turning it around on the shelf, and it ran for an hour."),
 ("My hall clock stops whenever I move it onto a particular shelf. On the mantel it works perfectly.","I cannot tell whether the shelf or the clock is at fault.","It seems that the position matters, at least."),
 ("My clock keeps stopping on the bookcase, though it runs perfectly on the mantelpiece.","The shelf looks level to me.","Turning the clock around made it run for nearly an hour."),
]
for arm,cls in [('baseline',DiscoveryJudgmentVisit),('candidate',ClockPositionVisit)]:
 for i,(q,detail,follow) in enumerate(cards):
    v=cls(Individual(),f'FreshClockVisitor{i}')
    for n in range(5):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=detail if not REPAIR.search(r) else "I'm not sure I can tell you more about that."
        elif n==1:q=follow if not REPAIR.search(r) else "I'm not sure I can tell you more about that."
        elif n==2:q="I shall have the clockmaker look at it."
        elif n==3:q="What do you think of genteel coercion?"
