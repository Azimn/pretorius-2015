"""Fresh author-aware, response-contingent visitor probes; not human ratings."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_detail_judgment import DetailJudgmentVisit
from pach_semantic_judgment import SemanticJudgmentVisit
cases=json.loads((Path(__file__).parent/'cases.json').read_text())
cls=SemanticJudgmentVisit if sys.argv[1]=='candidate' else DetailJudgmentVisit
questions=['Could the proof satisfy you?','What further information could you need?',
           'Would the evidence count as adequate proof?','What remains unproven?',
           'Is the proof sufficient?','What could you require to verify?']
for i,question in enumerate(questions):
    v=cls(Individual(),f'fresh-{i}')
    prefix=cases[f'{"dev" if i<2 else "held"}-{i}-eye-0'][:-1]
    for n,q in enumerate(prefix+[question]):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
    # The next turn depends on the reply; the two arms may diverge.
    q='I shall look for that information.' if t['route']=='detail_judgment' else 'I meant the evidence we were discussing.'
    r,t=v.turn(q)
    print(json.dumps(dict(visitor=i,turn=n+1,input=q,reply=r,trace=t)))
    # Confirm one-use: never allow revived old source detail.
    q='Would that convince you?'
    r,t=v.turn(q)
    print(json.dumps(dict(visitor=i,turn=n+2,input=q,reply=r,trace=t)))
