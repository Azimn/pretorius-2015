"""A visitor supplies a counterexample only after the delivered criterion."""
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_opinion_reason import REASONS
from pach_challenge_evidence import ChallengeEvidenceVisit
from pach_counterexample import CounterexampleVisit
from test_pach_opinion_challenge import CASES
from test_pach_counterexample import CLAIMS
cls=CounterexampleVisit if sys.argv[1]=="candidate" else ChallengeEvidenceVisit
for i,((topic,_,objection),claim) in enumerate(zip(CASES,CLAIMS)):
    v=cls(Individual(), f"adaptive-{i}")
    q="What are your thoughts on "+BANK[topic].topic+"?"
    for n in range(6):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
        if n==0:q="Why?" if r==BANK[topic].speech else "What do you think of "+BANK[topic].topic+"?"
        elif n==1:q=objection if r==REASONS[topic] else "Why?"
        elif n==2:q="What would convince you?" if t["route"]=="opinion_challenge" else "I was objecting to your reason."
        elif n==3:q=claim if t["route"]=="challenge_evidence" else "I meant your criterion."
        elif n==4:q="What do you think of gin before breakfast?" if t["route"]=="counterexample" else "I was telling you the result."
