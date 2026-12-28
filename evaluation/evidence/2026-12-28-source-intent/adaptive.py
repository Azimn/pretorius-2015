import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_source_intent import SourceIntentVisit
from pach_evidence_intent import EvidenceIntentVisit
cls=SourceIntentVisit if sys.argv[1]=='candidate' else EvidenceIntentVisit
cases=json.loads((p/'cases.json').read_text())
questions=['Did you witness the result personally?','Was this your own finding?','Has that been confirmed?','Do you know it for sure?','Was the claim based on my statement?','Does the finding depend on my testimony?']
for i,q in enumerate(questions):
 v=cls(Individual(),f'visitor-{i}')
 def turn(q):
  r,t=v.turn(q);t.pop('elapsed_ms',None);print(json.dumps(dict(case=i,turn=len(v.history),input=q,reply=r,trace=t)));return r,t
 for line in cases[f'{i}-{("report","counter","unknown")[i%3]}-observation-0'][:-2]:turn(line)
 r,t=turn(q)
 if t['route']=='source_status':turn('What would count as proof?')
 else:turn('I am asking whether you examined it yourself, Doctor.')
