"""Response-contingent author-aware probes, not human scoring."""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_notice_messenger import NoticeMessengerVisit
from pach_notice_servant import NoticeServantVisit
profiles=[
 ("tea","My friend invited me to tea, but I feel obliged to go.","My host says I need not come.","I doubt that my note ever reached my host.","My host sent word through a servant."),
 ("lecture","My neighbour invited me to a lecture, but I feel obliged to attend.","My host insists that I come.","Apparently my host did not receive the letter.","A servant told me I must attend."),
 ("recital","An old acquaintance invited me to a recital, but I feel obliged to go.","My host says I need not come.","I cannot be certain my letter reached my host.","My host sent word through a servant that I need not come."),
 ("dinner","My cousin invited me to dinner, but I feel obliged to accept.","My host insists that I come.","It turns out my letter never arrived.","My host sent word through a servant that I must attend."),
 ("supper","A colleague has invited me to supper, but I feel obliged to accept.","My host says I need not come.","Apparently my host did not receive the letter.","My host's servant delivered the reply."),
]
for arm,cls in (("prior",NoticeMessengerVisit),("candidate",NoticeServantVisit)):
 count=collections.Counter()
 with (Path(sys.argv[1])/f"adaptive-{arm}.jsonl").open("x") as f:
  for visitor,q,status,correction,source in profiles:
   v=cls(Individual(),visitor)
   for i in range(9):
    r,t=v.turn(q);count[t["route"]]+=1
    f.write(json.dumps(dict(visitor=visitor,turn=i+1,input=q,reply=r,trace=t),ensure_ascii=False)+"\n")
    if i==0:q="I have already promised to attend."
    elif i==1:q="I sent word that I must cancel."
    elif i==2:q=status
    elif i==3:q=correction
    elif i==4:q=source
    elif i==5:q="The servant says my host sent him to excuse me." if "servant" in r.lower() else "Has my host received it?"
    elif i==6:q="Am I still expected to attend?"
    elif i==7:q="Has my host received it?"
 print(arm,dict(count))
