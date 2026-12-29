"""Author-aware response-contingent probe. Includes deliberately unsupported wording."""
import json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_objection_transfer import ObjectionTransferVisit, SHAPES
from pach_coercion_challenge import CoercionChallengeVisit
forms=(
 ("But the sponsor provided the funds.", "He paid every penny of the bill."),
 ("But surely agreement is a good thing.", "Surely it is better to get what you expected."),
 ("But the boy could be wrong.", "Perhaps the boy has misunderstood the apparatus."),
 ("But the professor has more training.", "Surely a professor is more likely to be right."),
 ("But he had some choice.", "He could have refused, couldn't he?"),
 ("But the view is worth the trouble.", "I should think that view would compensate for the stairs."),
)
for topic, variants in zip(SHAPES, forms):
 for j, objection in enumerate(variants):
  for mode,cls in (("baseline",CoercionChallengeVisit),("candidate",ObjectionTransferVisit)):
   v=cls(Individual(),"fresh-"+topic)
   def turn(raw):
    r,t=v.turn(raw);t.pop("elapsed_ms",None)
    print(json.dumps(dict(topic=topic,variant=j,arm=mode,input=raw,reply=r,trace=t)))
    return t
   turn("What do you think of "+topic+"?")
   turn("Could you explain the reasoning behind that?")
   t=turn(objection)
   if t["route"]=="opinion_challenge":
    turn("Can you give me a concrete example?")
   else:
    turn("What do you think of gin before breakfast?")
