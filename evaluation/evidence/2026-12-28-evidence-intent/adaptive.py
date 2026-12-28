import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_evidence_intent import EvidenceIntentVisit
from pach_evidence_threshold import EvidenceThresholdVisit
cls=EvidenceIntentVisit if sys.argv[1]=='candidate' else EvidenceThresholdVisit
cases=json.loads((p/'cases.json').read_text())
questions=['What records would convince you?','How could we confirm the finding?','What would make the claim persuasive?','What remains to be verified?','What evidence would you require?','What might you look for?']
for i,q in enumerate(questions):
 v=cls(Individual(),f'visitor-{i}')
 def turn(q):
  r,t=v.turn(q);t.pop('elapsed_ms',None);print(json.dumps(dict(case=i,turn=len(v.history),input=q,reply=r,trace=t)));return r,t
 for line in cases[f'{i}-{("report","counter","unknown")[i%3]}-fresh-0'][:-1]:turn(line)
 r,t=turn(q)
 if t['route']=='evidence_threshold':turn('What do you think of receiving an uninvited guest?')
 else:turn('I am asking what would convince you, Doctor.')
