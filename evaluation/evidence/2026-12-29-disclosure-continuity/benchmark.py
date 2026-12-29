"""Matched same-process CPU cost, no claim of Pentium III performance."""
import json,platform,sys,time,statistics
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_social_valuation import SocialValuationVisit
from pach_disclosure_continuity import DisclosureContinuityVisit
cases=json.loads((p/'cases.json').read_text())
rows=[]
for trial in range(6):
  for arm,cls in ((('base',SocialValuationVisit),('candidate',DisclosureContinuityVisit)) if trial%2==0 else (('candidate',DisclosureContinuityVisit),('base',SocialValuationVisit))):
    start=time.process_time_ns(); turns=0
    for repeat in range(10):
      for name,qs in cases.items():
        v=cls(Individual(),name)
        for q in qs:v.turn(q);turns+=1
    rows.append(dict(arm=arm,trial=trial,turns=turns,cpu_us_per_turn=(time.process_time_ns()-start)/1000/turns))
print(json.dumps(dict(platform=platform.platform(),python=sys.version,rows=rows,median={a:statistics.median(r['cpu_us_per_turn'] for r in rows if r['arm']==a) for a in ['base','candidate']}),indent=2))
