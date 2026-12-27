"""Postbuild author-aware response-conditioned visits, not human quality scoring."""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_obligation_withdrawal import ObligationWithdrawalVisit
from pach_notice_phrasing import NoticePhrasingVisit
profiles=[
 ("tea","My friend invited me to tea, but I feel obliged to go.","I wrote to my host explaining that I cannot attend.","My host received my note."),
 ("dinner","My cousin invited me to dinner, but I feel obliged to accept.","I sent my host a note saying I cannot attend.","My host says I need not come."),
 ("recital","An old acquaintance invited me to a recital, but I feel obliged to go.","I cancelled my engagement.","My host insists that I come."),
 ("lecture","My neighbour invited me to a lecture, but I feel obliged to attend.","I have written a letter withdrawing from the engagement.","My host says I need not come."),
 ("supper","A colleague has invited me to supper, but I feel obliged to accept.","I sent word that I must cancel.","My host has not yet replied."),
]
for arm,cls in (("prior",ObligationWithdrawalVisit),("candidate",NoticePhrasingVisit)):
 counts=collections.Counter()
 with open(Path(sys.argv[1])/f"adaptive-{arm}.jsonl","x") as f:
  for visitor,initial,change,status in profiles:
   v=cls(Individual(),visitor);q=initial
   for i in range(5):
    r,t=v.turn(q);counts[t["route"]]+=1
    f.write(json.dumps(dict(visitor=visitor,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
    if i==0:q="I have already promised to attend."
    elif i==1:q=change
    elif i==2:q=status if "host" in r.lower() or "word" in r.lower() else "Have I broken my promise?"
    elif i==3:q="Am I still expected to attend?" if "host" in r.lower() or "released" in r.lower() else "Should I go after all?"
 print(arm,dict(counts))
