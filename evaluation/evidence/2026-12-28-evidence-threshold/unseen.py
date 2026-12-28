import json,sys
from pathlib import Path
d=Path(__file__).resolve().parent;sys.path.insert(0,str(d.parents[2]))
from pach import Individual
from pach_evidence_threshold import EvidenceThresholdVisit
from pach_source_status import SourceStatusVisit
rows=[]
for name,seq in json.loads((d/'unseen.json').read_text()).items():
 for cls in (SourceStatusVisit,EvidenceThresholdVisit):
  v=cls(Individual(),name)
  for q in seq:r,t=v.turn(q)
  rows.append(dict(case=name,configuration=cls.__name__,input=q,reply=r,route=t['route']))
print(json.dumps(rows,indent=2))
