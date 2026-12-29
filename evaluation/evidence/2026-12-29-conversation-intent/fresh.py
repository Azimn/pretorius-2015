"""New response-contingent visitors; author-aware, not independent human judging."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_invitation_limits import InvitationLimitsVisit
from pach_conversation_intent import ConversationIntentVisit
from evaluation.pach_adaptive import REPAIR
cards=[
 ("The garden looks quite different in November.", "I wasn't asking a question.", "I rather like bare trees."),
 ("I have been sorting some old sheet music.", "I only wanted to tell you a little about my afternoon.", "There were some quite amusing titles."),
 ("I have been sitting in the library for most of the morning.", "I was only telling you about it.", "It was a pleasant change from my work."),
 ("My sister gave me a parcel this afternoon.", "I meant to tell you, not ask you anything.", "She wrapped it most prettily."),
 ("My neighbour invited me to tea, but I feel obliged to go.", "I had no wish for advice.", "I shall settle it myself."),
]
for arm,cls in [('baseline',InvitationLimitsVisit),('candidate',ConversationIntentVisit)]:
 for i,(q,correction,detail) in enumerate(cards):
    v=cls(Individual(),f'FreshOrdinaryVisitor{i}')
    for n in range(4):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=correction if REPAIR.search(r) or "Decline if" in r else "I did not mean anything very particular by it."
        elif n==1:q="Very well. I shall leave that subject." if REPAIR.search(r) else detail
        elif n==2:q="Good night."
