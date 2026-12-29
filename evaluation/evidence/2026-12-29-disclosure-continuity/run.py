import json,sys,pathlib
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_social_valuation import SocialValuationVisit
from evaluation.pach_adaptive import REPAIR
arm=sys.argv[1]; cls=SocialValuationVisit
if arm=='candidate':
 from pach_disclosure_continuity import DisclosureContinuityVisit
 cls=DisclosureContinuityVisit
rows=[]
for name,qs in json.loads((p/'cases.json').read_text()).items():
 v=cls(Individual(),name)
 for q in qs:
  r,t=v.turn(q);t.pop('elapsed_ms',None)
  rows.append(dict(visit=name,input=q,reply=r,trace=t))
(p/(arm+'.jsonl')).write_text(''.join(json.dumps(x)+'\n' for x in rows))
print(arm,len(rows),sum(bool(REPAIR.search(x['reply'])) for x in rows),sum(x['trace']['calls'] for x in rows))
