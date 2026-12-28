import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_evidence_detail import EvidenceDetailVisit
from pach_inspection_followup import InspectionFollowupVisit
cls=InspectionFollowupVisit if sys.argv[1]=='candidate' else EvidenceDetailVisit
cases=json.loads((Path(__file__).parent/'cases.json').read_text())
for i in range(6):
    v=cls(Individual(),f'live-{i}')
    def turn(q):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=len(v.history),input=q,reply=r,trace=t)))
        return r,t
    for q in cases[f'{i}-report'][:-1]:r,t=turn(q)
    if t['route']=='evidence_detail':
        q=cases[f'{i}-'+('report','negative','unknown')[i%3]][-1]
    else:q="I meant I examined it myself."
    r,t=turn(q)
    if t['route']=='inspection_followup':
        q="Does that alter your opinion?" if t['finding_kind']!='unresolved_inspection' else "Then I shall leave the question open."
    else:q="I was answering your question about the evidence."
    turn(q)
