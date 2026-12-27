"""Response-contingent visitors ask for a criterion or example only after dissent."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_opinion_reason import REASONS
from pach_challenge_uptake import ChallengeUptakeVisit
from pach_challenge_evidence import ChallengeEvidenceVisit
from test_pach_opinion_challenge import CASES
cls=ChallengeEvidenceVisit if sys.argv[1]=='candidate' else ChallengeUptakeVisit
for i,(topic,_,variant) in enumerate(CASES):
    v=cls(Individual(),f"adaptive-{i}")
    q="What are your thoughts on "+BANK[topic].topic+"?"
    for n in range(6):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
        if n==0:q="Why do you say that?" if r==BANK[topic].speech else "What do you think of "+BANK[topic].topic+"?"
        elif n==1:q=variant if r==REASONS[topic] else "Why?"
        elif n==2:q="I'm still not convinced." if t["route"]=="opinion_challenge" else "I was objecting to your reason."
        elif n==3:q=("Can you give me a concrete example?" if i%2 else "What would count as evidence?") if t["route"]=="challenge_uptake" else "What would convince you?"
        elif n==4:q="What do you think of gin before breakfast?" if t["route"]=="challenge_evidence" else "I meant a concrete example."
