"""New response-contingent visits, authored only after candidate implementation."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_claim_source import ClaimSourceVisit
from pach_claim_detail import ClaimDetailVisit
from pach_opinions500 import BANK
from test_pach_opinion_challenge import CASES
from test_pach_counterexample import CLAIMS
details=['He noticed the needle tremble.','The two trials were both at the same temperature.','A crack in the rim.','The other observer used a different instrument.','He was still living there after a fortnight.','They drew it up on ropes.']
cls=ClaimDetailVisit if sys.argv[1]=='candidate' else ClaimSourceVisit
for i,((topic,_,objection),claim,detail) in enumerate(zip(CASES,CLAIMS,details)):
    v=cls(Individual(),f'fresh-{i}')
    q="What do you think of "+BANK[topic].topic+"?"
    for n in range(8):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
        if n==0:q='Why?'
        elif n==1:q=objection
        elif n==2:q='What would convince you?'
        elif n==3:q=claim
        elif n==4:q='I saw it myself.' if i%2==0 else 'I read it in the laboratory register.'
        elif n==5:q=detail
        elif n==6:q='Very well, we shall leave it there.' if t['route']=='claim_detail' else 'That was the detail you asked for.'
