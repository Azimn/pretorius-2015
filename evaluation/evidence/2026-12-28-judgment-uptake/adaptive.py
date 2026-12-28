"""Author-aware response-contingent visitors, not independent ratings."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_semantic_judgment import SemanticJudgmentVisit
from pach_judgment_uptake import JudgmentUptakeVisit
cls=JudgmentUptakeVisit if sys.argv[1]=='candidate' else SemanticJudgmentVisit
cases=json.loads((Path(__file__).parent/'cases.json').read_text())
for i in range(6):
    v=cls(Individual(),f'live-{i}')
    def turn(q):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=len(v.history),input=q,reply=r,trace=t)))
        return r,t
    for q in cases[f'{i}-eye-intent'][:-2]:
        r,t=turn(q)
    r,t=turn('What further proof would you require?')
    if t['route']=='detail_judgment':
        q=['I will seek the evidence.','I cannot find that proof.','I shall not pursue that further.',
           'I already have the information.','I will look for the proof.','I have no evidence.'][i]
    else:
        q='I meant the evidence we were discussing.'
    r,t=turn(q)
    # Branch according to whether the Doctor acknowledged the uptake.
    q='I shall leave the matter there.' if t['route']=='judgment_uptake' else 'I meant to answer you.'
    turn(q)
