"""Author-aware variant probes with response-contingent next inputs."""
import sys,json,re
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_privacy_closure import PrivacyClosureVisit
from pach_sensory_comparison import SensoryComparisonVisit
from evaluation.pach_adaptive import REPAIR
cards=[
("I have heard that tea tastes different in a china cup than in a thick earthenware one. I have never been able to decide.",
 "The tea came from the same pot. Both cups were clean.","The thicker cup seemed to keep the tea warm longer. I did not measure it.","I prefer the earthenware cup, but I cannot say that it is the taste I prefer."),
("I am told that ink looks darker on smooth paper than on rough paper. I cannot decide.",
 "The ink came from the same bottle. Both specimens were dry.","The ink seemed darker on the smooth paper. I did not measure it.","I prefer the rough paper, but I cannot say that it is the color I prefer."),
("I have heard that a voice sounds clearer in a bare room than in a furnished room. I have never been able to decide.",
 "The same person spoke. Both rooms were quiet.","The voice seemed clearer in the furnished room. I did not measure it.","I prefer the bare room, but I cannot say that it is the sound I prefer."),
("Does the cup make a difference to the taste of tea?",
 "The tea came from the same pot. Both cups were clean.","The thicker cup seemed to keep the tea warm longer. I did not measure it.","I prefer the earthenware cup, but I cannot say that it is the taste I prefer.")
]
for arm,cls in (("baseline",PrivacyClosureVisit),("candidate",SensoryComparisonVisit)):
 for i,(q,control,result,preference) in enumerate(cards):
    v=cls(Individual(),f"Fresh{i}")
    for n in range(4):
        r,t=v.turn(q);t.pop("elapsed_ms",None)
        print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
        if n==0:q=preference if REPAIR.search(r) else control
        elif n==1:q=result if "?" in r and not REPAIR.search(r) else "What do you think of genteel coercion?"
        elif n==2:q="What do you think of genteel coercion?" if q==result else "Why?"
