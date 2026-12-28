import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_evidence_intent import EvidenceIntentVisit
from pach_evidence_threshold import EvidenceThresholdVisit
c=json.loads((p/'cases.json').read_text())
phrases=[
 ('positive','What type of records might satisfy you?'),
 ('positive','What observations would you require?'),
 ('positive','What would make that finding reliable?'),
 ('positive','How should you demonstrate the claim?'),
 ('positive','What remains to be confirmed?'),
 ('positive','What could you have to see?'),
 ('positive','What evidence would finally convince you?'),
 ('positive','Which observations would resolve this?'),
 ('negative','What evidence would satisfy the committee?'),
 ('negative','How could we verify the payment?'),
 ('negative','What would make the account not credible?'),
 ('negative','What would you want me to do?'),
 ('negative','What would you require as proof of my loyalty?'),
 ('negative','What would convince you that I am your master?')]
rows=[]
for i in range(6):
 for group,q in phrases:
  for cls in (EvidenceThresholdVisit,EvidenceIntentVisit):
   v=cls(Individual(),str(i))
   for t in c[f'{i}-unknown-fresh-0'][:-1]+[q]:r,z=v.turn(t)
   rows.append(dict(topic=i,expected=group,configuration=cls.__name__,input=q,reply=r,route=z['route']))
print(json.dumps(rows,indent=2))
