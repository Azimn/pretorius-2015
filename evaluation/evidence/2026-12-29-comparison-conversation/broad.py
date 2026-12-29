"""Replay the existing two response-contingent cohorts as a regression control."""
from pathlib import Path
import sys,json,collections
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_comparison_conversation import ComparisonConversationVisit
from pach_sensory_comparison import SensoryComparisonVisit
from evaluation.pach_adaptive import Visitor, REPAIR, META
data=json.loads((p.parents[1]/'pach_adaptive_goals.json').read_text())
cards={c['key']:c for c in data['cards']}
rows={}
for arm,cls in (('baseline',SensoryComparisonVisit),("candidate",ComparisonConversationVisit)):
    individual=Individual()
    arm_rows=[]
    for profile in data['visitors']:
        v=Visitor(profile,cards)
        actor=cls(individual,profile['key'])
        reply=None
        for n in range(30):
            q,decision,topic=v.next(reply)
            reply,trace=actor.turn(q);trace.pop('elapsed_ms',None)
            arm_rows.append(dict(cohort=profile['cohort'],visitor=profile['key'],turn=n+1,input=q,decision=decision,topic=topic,reply=reply,trace=trace))
    rows[arm]=arm_rows
    (p/('broad-'+arm+'.jsonl')).write_text(''.join(json.dumps(row)+'\n' for row in arm_rows))
summary={arm:dict(turns=len(items),repairs=sum(bool(REPAIR.search(x['reply'])) for x in items),meta=sum(bool(META.search(x['reply'])) for x in items),calls=sum(x['trace']['calls'] for x in items)) for arm,items in rows.items()}
summary['equal_rows']=sum(x==y for x,y in zip(rows['baseline'],rows['candidate']))
print(json.dumps(summary,indent=2))
