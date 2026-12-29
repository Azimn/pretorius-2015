import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_sensory_comparison import SensoryComparisonVisit
from pach_comparison_conversation import ComparisonConversationVisit
from evaluation.pach_adaptive import REPAIR
cases=json.loads((p/"cases.json").read_text())
rows={}
for arm,cls in (("before",SensoryComparisonVisit),("after",ComparisonConversationVisit)):
    items=[]
    for name,qs in cases.items():
        v=cls(Individual(),name)
        for n,q in enumerate(qs):
            r,t=v.turn(q);t.pop("elapsed_ms",None)
            items.append(dict(visitor=name,turn=n+1,input=q,reply=r,trace=t))
    rows[arm]=items
    (p/(arm+".jsonl")).write_text("".join(json.dumps(x)+"\n" for x in items))
print(json.dumps(dict(turns=len(rows["before"]),before_repairs=sum(bool(REPAIR.search(x["reply"])) for x in rows["before"]),after_repairs=sum(bool(REPAIR.search(x["reply"])) for x in rows["after"]),exact=sum(x==y for x,y in zip(rows["before"],rows["after"])),route_changes=sum(x["trace"]["route"]!=y["trace"]["route"] for x,y in zip(rows["before"],rows["after"]))),indent=2))
