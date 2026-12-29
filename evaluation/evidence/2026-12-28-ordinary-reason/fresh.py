"""Author-aware adaptive probes; the next turn depends on the actual reply."""
import json,pathlib,sys
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P.parents[2]))
from pach import Individual
from pach_opinion_reason import REASONS
from pach_return_phrasing import ReturnPhrasingVisit
from pach_ordinary_reason import OrdinaryReasonVisit
from pach_opinions500 import BANK
FRESH=[
 ('receiving an uninvited guest',"Could you say a little more about your reasons?"),
 ('making a companion to order',"I am curious how you came to that conclusion."),
 ('novel that punishes everybody',"I do not quite follow your reasoning."),
 ('wax figure mistaken for a living man',"Would you explain the reasoning behind that?"),
 ('suspecting oneself of vanity',"What is the reason for that opinion?"),
 ('discoveries made by amateurs',"What led you to think that?")
]
for topic,request in FRESH:
 for mode,cls in [('baseline',ReturnPhrasingVisit),('candidate',OrdinaryReasonVisit)]:
    v=cls(Individual(),topic)
    turns=[]
    def turn(q):
        r,t=v.turn(q);t.pop('elapsed_ms',None);turns.append({'input':q,'reply':r,'trace':t});return r,t
    r,t=turn("What do you think of "+topic+"?")
    assert r==BANK[topic].speech
    r,t=turn(request)
    if t['route']=='opinion_reason':
        turn("Why?") # test one-use reason, not another arbitrary claim
    else:
        turn("Why do you say that?") # ordinary recovery after a missed turn
    print(json.dumps({'topic':topic,'mode':mode,'exact_reason':r==REASONS[topic],'turns':turns}))
