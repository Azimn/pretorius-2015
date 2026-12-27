"""New response-contingent author visits following a qualified detail."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_claim_detail import ClaimDetailVisit
from pach_detail_judgment import DetailJudgmentVisit
cases=json.loads((Path(__file__).parent/'cases.json').read_text())
cls=DetailJudgmentVisit if sys.argv[1]=='candidate' else ClaimDetailVisit
requests=['Does that settle the matter','What further evidence would you require?','Are you satisfied with that?','What remains to be established?','Would you call that conclusive?','What else must I establish?']
for i,question in enumerate(requests):
    v=cls(Individual(),f'fresh-{i}')
    turns=cases[f'positive-{i}-document-0'][:-1]+[question]
    for n,q in enumerate(turns):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
    q='Then I shall look for that.' if t['route']=='detail_judgment' else 'I meant the evidence I just described.'
    r,t=v.turn(q)
    print(json.dumps(dict(visitor=i,turn=n+1,input=q,reply=r,trace=t)))
