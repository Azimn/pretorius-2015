"""Author-aware response-conditioned visits; neither blind nor a human rating."""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_notice_phrasing import NoticePhrasingVisit
from pach_notice_correction import NoticeCorrectionVisit
from pach_notice_correction_transfer import NoticeCorrectionTransferVisit
profiles=[
 ("tea","My friend invited me to tea, but I feel obliged to go.","My host received my note.","Apparently my host did not receive my note."),
 ("lecture","My neighbour invited me to a lecture, but I feel obliged to attend.","My host says I need not come.","My host merely acknowledged my note."),
 ("dinner","My cousin invited me to dinner, but I feel obliged to accept.","My host insists that I come.","My host has agreed to let me withdraw after all."),
 ("recital","An old acquaintance invited me to a recital, but I feel obliged to go.","My host received my note.","The post failed to deliver my letter."),
 ("supper","A colleague has invited me to supper, but I feel obliged to accept.","My host says I need not come.","I am uncertain whether my host has released me."),
]
for arm,cls in (("prior",NoticeCorrectionVisit),("candidate",NoticeCorrectionTransferVisit)):
 counts=collections.Counter()
 with open(Path(sys.argv[1])/f"adaptive-{arm}.jsonl","x") as f:
  for visitor,q,status,change in profiles:
   v=cls(Individual(),visitor)
   for i in range(6):
    r,t=v.turn(q);counts[t["route"]]+=1
    f.write(json.dumps(dict(visitor=visitor,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
    if i==0:q="I have already promised to attend."
    elif i==1:q="I sent word that I must cancel."
    elif i==2:q=status
    elif i==3:q=change
    elif i==4:q="Has my host received it?" if "arrival" in r.lower() or "wrong person" in r.lower() else "Am I still expected to attend?"
 print(arm,dict(counts))
