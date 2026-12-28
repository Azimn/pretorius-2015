import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_source_status import SourceStatusVisit
from pach_evidence_threshold import EvidenceThresholdVisit
cls=EvidenceThresholdVisit if sys.argv[1]=='candidate' else SourceStatusVisit
cases=json.loads((p/'cases.json').read_text())
for i in range(6):
 v=cls(Individual(),f'visitor-{i}')
 def turn(q):
  r,t=v.turn(q);t.pop('elapsed_ms',None);print(json.dumps(dict(case=i,turn=len(v.history),input=q,reply=r,trace=t)));return r,t
 for q in cases[f'{i}-{("report","counter","unknown")[i%3]}-{("direct","ack","repeat")[i//2]}-proof']:r,t=turn(q)
 if t['route']=='evidence_threshold':turn('What do you think of receiving an uninvited guest?')
 else:turn('I am asking what would convince you, Doctor.')
