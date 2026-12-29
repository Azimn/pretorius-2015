"""Author-aware response-contingent literary visits."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_portrait_judgment import PortraitJudgmentVisit
from pach_literary_judgment import LiteraryJudgmentVisit
from evaluation.pach_adaptive import REPAIR
cards=[
("I have just finished a story in which the least respectable character was the only one who acted honourably in the final chapter.", "She returned a valuable object that the respectable hero had quietly taken.", "The author nevertheless punished her in the final chapter and rewarded the hero.", "I shall look for a different book."),
("I have just read a book in which the most admirable character was the only one who acted dishonorably at the end.", "The ending seemed to me more interesting than the rest of the story.", "I suspect that the writer was afraid that readers would approve of the wrong person.", "I will look for a different book."),
("I read a novel in which the least admirable character was the only one who acted honorably in the final chapter.", "The ending seemed to me less interesting than the rest of the novel.", "I wonder whether the writer was afraid that the readers would approve of the wrong person.", "I will look for a better book."),
("The scoundrel was the only decent fellow in the book I read yesterday.", "The ending seemed to me less interesting than the rest of the novel.", "I wonder whether the writer was afraid that the readers would approve of the wrong person.", "I will look for a better book.")
]
for arm,cls in [('baseline',PortraitJudgmentVisit),('candidate',LiteraryJudgmentVisit)]:
 for i,(q,detail,follow,close) in enumerate(cards):
    v=cls(Individual(),f'FreshLiteraryVisitor{i}')
    for n in range(5):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=detail if 'character do?' in r else "I am not sure I can tell you more about that."
        elif n==1:q=follow if not REPAIR.search(r) else "I am not sure I can tell you more about that."
        elif n==2:q=close
        elif n==3:q="What do you think of genteel coercion?"
