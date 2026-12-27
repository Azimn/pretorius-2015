"""Separate response-contingent visitors; no candidate tuning against these."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_opinions500 import BANK
from pach_opinion_reason import OpinionReasonVisit, REASONS
from test_pach_opinion_challenge import CASES
cls=OpinionReasonVisit
if sys.argv[1]=='candidate':
    from pach_opinion_challenge import OpinionChallengeVisit
    cls=OpinionChallengeVisit
for i,(topic,_,variant) in enumerate(CASES):
    v=cls(Individual(),f"adaptive-{i}")
    q="What are your thoughts on "+BANK[topic].topic+"?"
    for n in range(4):
        r,t=v.turn(q)
        print(json.dumps(dict(visitor=i,turn=n,input=q,reply=r,trace=t)))
        if n==0:q="Why do you say that?" if r==BANK[topic].speech else "What do you think of "+BANK[topic].topic+"?"
        elif n==1:q=variant if r==REASONS[topic] else "Why?"
        elif n==2:q="I see your point." if t["route"]=="opinion_challenge" else "I was objecting to your reason."
