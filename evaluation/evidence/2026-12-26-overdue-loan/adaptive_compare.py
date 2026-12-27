"""Reuse the published response-conditioned visitor policy with offline arms."""
import collections,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from evaluation.pach_adaptive import Visitor
from pach_preference_phrasing import PreferencePhrasingVisit
from pach_overdue_loan import OverdueLoanVisit
from pach import Individual
data=json.loads((ROOT/'evaluation/pach_adaptive_goals.json').read_text())
cards={c['key']:c for c in data['cards']}
for label,cls in [('baseline',PreferencePhrasingVisit),('candidate',OverdueLoanVisit)]:
 for cohort in (1,2):
  counts=collections.Counter()
  out=Path(sys.argv[1])/f'{label}-{cohort}.jsonl'
  with out.open('x') as f:
   for p in data['visitors']:
    if p['cohort']!=cohort:continue
    visit=cls(Individual(),p['key']);visitor=Visitor(p,cards);reply=None
    for i in range(30):
     q,branch,topic=visitor.next(reply);reply,trace=visit.turn(q)
     counts[trace['route']]+=1
     row={'visitor':p['key'],'turn':i+1,'topic':topic,'branch':branch,
          'input':q,'reply':reply,'route':trace['route'],'calls':trace['calls'],
          'elapsed_ms':trace['elapsed_ms']}
     f.write(json.dumps(row,ensure_ascii=False)+'\n')
  print(label,cohort,dict(counts))
