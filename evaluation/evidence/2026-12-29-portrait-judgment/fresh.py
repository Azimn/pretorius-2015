"""Author-aware fresh response-contingent visits, not independent qualification."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_comparison_conversation import ComparisonConversationVisit
from pach_portrait_judgment import PortraitJudgmentVisit
from evaluation.pach_adaptive import REPAIR
cards=[
("A portrait of a colleague has been shown. He says the artist has made him look rather too solemn.", "The likeness is rather good.", "I suppose he wanted a more flattering portrait.", "The painting itself is good."),
("A portrait of an acquaintance has been displayed. She complains the painter has made her look much too severe.", "The resemblance is very good.", "I think she hoped for a more flattering likeness.", "The painting itself is rather poor."),
("A portrait of a friend has been exhibited. She says the artist has made her look too young.", "She wanted a likeness, or so she said before the sitting.", "I suspect she wanted a more flattering version of herself.", "The painting itself is rather good."),
("My aunt says that picture makes her look as though she's ninety.", "The resemblance is very good.", "I suspect she wanted a more flattering likeness.", "The painting itself is good."),
]
for arm,cls in [('baseline',ComparisonConversationVisit),('candidate',PortraitJudgmentVisit)]:
 for i,(q,details,motive,close) in enumerate(cards):
    v=cls(Individual(),f'NewPortraitVisitor{i}')
    for n in range(5):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=details if 'likeness?' in r else "I am not sure I can tell you more about that."
        elif n==1:q=motive if not REPAIR.search(r) else "I am not sure I can tell you more about that."
        elif n==2:q=close
        elif n==3:q="What do you think of genteel coercion?"
