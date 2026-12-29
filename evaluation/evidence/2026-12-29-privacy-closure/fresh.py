"""Held-out author-aware visitors; no human or film fidelity claim."""
import sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_quiet_company import QuietCompanyVisit
from pach_privacy_closure import PrivacyClosureVisit
from evaluation.pach_adaptive import REPAIR
openers=("I have had a wearying morning and would prefer a little quiet.",
"I feel rather worn out and would rather sit quietly.",
"I would be grateful for some quiet company.",
"I am rather tired and do not much feel like talking.",
"I could do with a quiet moment.")
for arm,cls in (("baseline",QuietCompanyVisit),("candidate",PrivacyClosureVisit)):
    for i,q in enumerate(openers):
        v=cls(Individual(),f"Fresh{i}")
        for n in range(6):
            r,t=v.turn(q);t.pop("elapsed_ms",None)
            print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
            if n==0:q="No need to ask me about it." if i%2 else "I don't much wish to explain."
            elif n==1:q="I would prefer to keep it to myself." if i%2 else "I would rather not go into it."
            elif n==2:q="I am not sure I can tell you more about that." if REPAIR.search(r) else "I have nothing further to say about it."
            elif n==3:q="What do you think of genteel coercion?"
            elif n==4:q="Why?"
