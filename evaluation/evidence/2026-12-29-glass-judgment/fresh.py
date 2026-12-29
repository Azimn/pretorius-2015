"""Author-aware adaptive visitors; not independent ratings."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_garden_judgment import GardenJudgmentVisit
from pach_glass_judgment import GlassJudgmentVisit
from evaluation.pach_adaptive import REPAIR
for arm,cls in [('baseline',GardenJudgmentVisit),('candidate',GlassJudgmentVisit)]:
 for i,(q,detail,follow,close) in enumerate(json.loads((p/'fresh-cards.json').read_text())):
    v=cls(Individual(),f'FreshGlassVisitor{i}')
    for n in range(5):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=detail if ('plate' in r.lower() or 'glass' in r.lower()) and not REPAIR.search(r) else "I'm not sure I can tell you more about that."
        elif n==1:q=follow if not REPAIR.search(r) else "I'm not sure I can tell you more about that."
        elif n==2:q=close
        elif n==3:q="What do you think of genteel coercion?"
