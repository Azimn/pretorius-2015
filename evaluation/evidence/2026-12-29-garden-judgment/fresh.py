"""Author-aware response-contingent visitor checks, not independent human scores."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_literary_judgment import LiteraryJudgmentVisit
from pach_garden_judgment import GardenJudgmentVisit
from evaluation.pach_adaptive import REPAIR
cards=[
("My neighbour has filled her garden with flowers that all bloom at once. Very impressive for a fortnight, rather bare afterwards.","Mostly tulips. She has a magnificent row of them beside the wall.","She refuses to plant anything that flowers later because she thinks the arrangement would be spoiled.","I shall leave her to her tulips."),
("My neighbor has filled his garden with plants that all bloom at once. Splendid for a week, rather desolate afterward.","He is very proud of the display.","I should prefer a garden that has something to offer throughout the year.","I shall leave him to his tulips."),
("My neighbour has filled his garden with flowers that all flower at once. Splendid for a fortnight, rather bare afterward.","He is rather proud of the display.","I am not sure I can tell you more about that.","I shall leave him to his tulips."),
("Our next-door gardener spends all his effort on eight days of colour.","He is very proud of the display.","I should prefer a garden that has something to offer throughout the year.","I shall leave him to his tulips.")
]
for arm,cls in [('baseline',LiteraryJudgmentVisit),('candidate',GardenJudgmentVisit)]:
 for i,(q,detail,follow,close) in enumerate(cards):
    v=cls(Individual(),f'FreshGardenVisitor{i}')
    for n in range(5):
        r,t=v.turn(q);t.pop('elapsed_ms',None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=detail if 'garden' in r.lower() and not REPAIR.search(r) else "I am not sure I can tell you more about that."
        elif n==1:q=follow if not REPAIR.search(r) else "I am not sure I can tell you more about that."
        elif n==2:q=close
        elif n==3:q="What do you think of genteel coercion?"
