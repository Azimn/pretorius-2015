import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_evidence_detail import EvidenceDetailVisit
from pach_judgment_uptake import JudgmentUptakeVisit
cls=EvidenceDetailVisit if sys.argv[1]=='candidate' else JudgmentUptakeVisit
cases=json.loads((Path(__file__).parent/'cases.json').read_text())
for i in range(6):
    v=cls(Individual(),f'live-{i}')
    def turn(q):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=len(v.history),input=q,reply=r,trace=t)))
        return r,t
    for q in cases[f'{i}-inspection'][:-1]:
        r,t=turn(q)
    r,t=turn(cases[f'{i}-inspection'][-1] if t['route']=='detail_judgment' else 'What evidence are we discussing?')
    # Following the actual reply: give the missing result if asked; repair otherwise.
    turn(cases[f'{i}-report'][-1] if t['route']=='evidence_detail' else 'I meant that I had examined it myself.')
