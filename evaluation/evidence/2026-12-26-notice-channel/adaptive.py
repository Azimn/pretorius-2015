"""Fresh response-conditioned, author-aware visits; not human/blind qualification."""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_notice_correction_transfer import NoticeCorrectionTransferVisit
from pach_notice_channel import NoticeChannelVisit
profiles=[
 ("tea","My friend invited me to tea, but I feel obliged to go.","My host says I need not come.","I doubt that my note ever reached my host.","My host spoke to me directly."),
 ("lecture","My neighbour invited me to a lecture, but I feel obliged to attend.","My host insists that I come.","Apparently my host did not receive the letter.","My host telephoned me."),
 ("recital","An old acquaintance invited me to a recital, but I feel obliged to go.","My host says I need not come.","I cannot be certain my letter reached my host.","My host told me in person and insisted I attend."),
 ("dinner","My cousin invited me to dinner, but I feel obliged to accept.","My host insists that I come.","It turns out my letter never arrived.","My host told me face to face."),
 ("supper","A colleague has invited me to supper, but I feel obliged to accept.","My host says I need not come.","Apparently my host did not receive the letter.","My host telephoned me and said I need not come."),
]
for arm,cls in (("prior",NoticeCorrectionTransferVisit),("candidate",NoticeChannelVisit)):
 counts=collections.Counter()
 with open(Path(sys.argv[1])/f"adaptive-{arm}.jsonl","x") as f:
  for visitor,q,status,correction,channel in profiles:
   v=cls(Individual(),visitor)
   for i in range(8):
    r,t=v.turn(q);counts[t["route"]]+=1
    f.write(json.dumps(dict(visitor=visitor,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
    if i==0:q="I have already promised to attend."
    elif i==1:q="I sent word that I must cancel."
    elif i==2:q=status
    elif i==3:q=correction
    elif i==4:q=channel
    elif i==5:q="Has my host received it?" if "letter" in r.lower() else "Am I still expected to attend?"
    elif i==6:q="Should I go after all?" if "letter" in r.lower() else "Have I told my host?"
 print(arm,dict(counts))
