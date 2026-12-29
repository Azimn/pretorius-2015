"""Author-aware response contingent follow-ups on new utterances."""
import pathlib,sys,json
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P.parents[2]))
from pach import Individual
from pach_ordinary_reason import OrdinaryReasonVisit
from pach_coercion_challenge import CoercionChallengeVisit
for n,q in enumerate(["But he did offer him a choice.","But he was given a choice.","But the gentleman had an alternative.","But surely he had some choice.","But he never had a choice."]):
 for mode,cls in (("baseline",OrdinaryReasonVisit),("candidate",CoercionChallengeVisit)):
  v=cls(Individual(),"visit-"+str(n))
  seq=["What do you think of genteel coercion?","Could you explain the reasoning behind that?",q]
  for text in seq:
   r,t=v.turn(text);t.pop("elapsed_ms",None)
   print(json.dumps(dict(case=n,arm=mode,input=text,reply=r,trace=t)))
  text="Can you give me a concrete example?" if t["route"]=="opinion_challenge" else "What do you think of gin before breakfast?"
  r,t=v.turn(text);t.pop("elapsed_ms",None)
  print(json.dumps(dict(case=n,arm=mode,input=text,reply=r,trace=t)))
