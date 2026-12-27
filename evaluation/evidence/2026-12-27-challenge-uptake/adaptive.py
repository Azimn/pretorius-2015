"""Separate response-contingent probes of social uptake and a subsequent pivot."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_opinion_reason import REASONS
from pach_opinion_challenge import OpinionChallengeVisit
from pach_challenge_uptake import ChallengeUptakeVisit
from test_pach_opinion_challenge import CASES
cls=ChallengeUptakeVisit if sys.argv[1]=='candidate' else OpinionChallengeVisit
for i,(topic,_,variant) in enumerate(CASES):
    v=cls(Individual(),f"adaptive-{i}")
    q="What are your thoughts on "+BANK[topic].topic+"?"
    for n in range(5):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
        if n==0:q="Why do you say that?" if r==BANK[topic].speech else "What do you think of "+BANK[topic].topic+"?"
        elif n==1:q=variant if r==REASONS[topic] else "Why?"
        elif n==2:q=("I see what you mean." if i%2==0 else "I still disagree.") if t["route"]=="opinion_challenge" else "I was objecting to your reason."
        elif n==3:q="What do you think of gin before breakfast?" if t["route"]=="challenge_uptake" else "I meant your objection."
