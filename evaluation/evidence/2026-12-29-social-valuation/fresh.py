"""Frozen author-aware visitor cards, response-contingent, no human ratings."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_conversation_intent import ConversationIntentVisit
from pach_social_valuation import SocialValuationVisit
from evaluation.pach_adaptive import REPAIR
cards=json.loads((p/'fresh_cards.json').read_text())
for arm,cls in [('baseline',ConversationIntentVisit),('candidate',SocialValuationVisit)]:
 for i,(q,correction,detail) in enumerate(cards):
    v=cls(Individual(),f'FreshValuationVisitor{i}')
    for n in range(5):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=correction if REPAIR.search(r) else "I did not mean anything very particular by it."
        elif n==1:q="Very well. I shall leave that subject." if REPAIR.search(r) else detail
        elif n==2:q="Let us leave that then." if REPAIR.search(r) else "It was something I had never tried before."
        elif n==3:q="Good night."
