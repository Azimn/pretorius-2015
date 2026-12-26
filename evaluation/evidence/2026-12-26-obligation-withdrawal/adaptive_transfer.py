"""Author-aware new response-conditioned visits; not independent quality ratings."""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_obligation_revision import ObligationRevisionVisit
from pach_obligation_withdrawal import ObligationWithdrawalVisit
profiles=[
 ("tea","My friend asked me to attend tea, but I feel obliged to attend.","I have withdrawn my acceptance of the invitation to tea.","My host has not yet replied."),
 ("dinner","My neighbour invited me to dinner, but I feel obliged to accept.","I told my host I could not attend.","My host has objected to my withdrawal."),
 ("recital","An old acquaintance invited me to a recital, but I feel obliged to go.","I withdrew my acceptance.","My host has agreed to my withdrawal."),
 ("concert","My cousin asked me to attend a concert, but I feel obliged to go.","I have withdrawn my acceptance.","My host has acknowledged my message."),
 ("supper","A colleague has invited me to supper, but I feel obliged to accept.","I sent word that I must cancel.","My host has agreed to my withdrawal."),
]
for arm,cls in (("prior",ObligationRevisionVisit),("candidate",ObligationWithdrawalVisit)):
 counts=collections.Counter()
 with open(Path(sys.argv[1])/f"adaptive-{arm}.jsonl","x") as f:
  for visitor,initial,change,status in profiles:
   v=cls(Individual(),visitor);q=initial
   for i in range(5):
    r,t=v.turn(q);counts[t["route"]]+=1
    f.write(json.dumps(dict(visitor=visitor,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
    if i==0:q="I have already promised to attend."
    elif i==1:q=change
    elif i==2:q=status if "host" in r.lower() or "party" in r.lower() else "Have I broken my promise?"
    elif i==3:q="Am I still expected to attend?" if "withdraw" in r.lower() or "host" in r.lower() or "consent" in r.lower() else "Should I go after all?"
 print(arm,dict(counts))
