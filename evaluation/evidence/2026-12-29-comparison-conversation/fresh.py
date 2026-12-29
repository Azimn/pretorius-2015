"""Author-aware visitor adapts next input to the actual delivered reply."""
import sys, json
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_sensory_comparison import SensoryComparisonVisit
from pach_comparison_conversation import ComparisonConversationVisit
from evaluation.pach_adaptive import REPAIR
cards=[
("Could the material of the cup change how the tea tastes?", "pot", "The tea came from the same pot. Both cups were clean.", "The thicker cup seemed to keep the tea warm longer. I did not measure it.", "I would rather simply enjoy my tea."),
("Does the texture of the paper affect how dark the ink looks?", "bottle", "The ink came from the same bottle. Both specimens were dry.", "The ink seemed darker on the smooth paper. I did not measure it.", "I think I shall leave the comparison there."),
("Could the furniture in a room change the clarity of a voice?", "person", "The same person spoke. Both rooms were quiet.", "The voice seemed clearer in the bare room. I did not measure it.", "I would rather leave the question there."),
("Would that cup make my breakfast taste any better?", "pot", "The tea came from the same pot. Both cups were clean.", "The thicker cup seemed to keep the tea warm longer. I did not measure it.", "I would rather simply enjoy my tea.")
]
for arm,cls in (("baseline",SensoryComparisonVisit),("candidate",ComparisonConversationVisit)):
    for i,(q,trigger,control,result,close) in enumerate(cards):
        v=cls(Individual(),f"UnseenVisitor{i}")
        for n in range(5):
            r,t=v.turn(q);t.pop("elapsed_ms",None)
            print(json.dumps(dict(arm=arm,visitor=i,turn=n+1,input=q,reply=r,trace=t)))
            if n==0:q=control if trigger in r.lower() else "I have no measurements to offer."
            elif n==1:q=result if "?" in r and not REPAIR.search(r) else "I would rather leave the question there."
            elif n==2:q=close
            elif n==3:q="What do you think of genteel coercion?"
