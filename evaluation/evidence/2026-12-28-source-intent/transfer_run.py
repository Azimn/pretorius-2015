import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_source_intent import SourceIntentVisit
from pach_evidence_intent import EvidenceIntentVisit
c=json.loads((p/'cases.json').read_text())
phrases=[('positive','Have you personally examined that?'),('positive','Did you observe the claim yourself?'),('positive','Is the finding established?'),('positive','Has this been demonstrated?'),('positive','Are you depending on my testimony?'),('positive','Is this based on my statement?'),('positive','Is it merely my account?'),('negative','Did the sponsor witness that himself?'),('negative','Did you examine the painting personally?'),('negative','Is that not actually established?'),('negative','Does that depend on the sponsor?'),('negative','Are you relying on my account and my notes?')]
rows=[]
for i in range(6):
 for group,q in phrases:
  for cls in (EvidenceIntentVisit,SourceIntentVisit):
   v=cls(Individual(),str(i))
   for t in c[f'{i}-unknown-observation-0'][:-2]+[q]:r,z=v.turn(t)
   rows.append(dict(topic=i,expected=group,configuration=cls.__name__,input=q,reply=r,route=z['route']))
print(json.dumps(rows,indent=2))
