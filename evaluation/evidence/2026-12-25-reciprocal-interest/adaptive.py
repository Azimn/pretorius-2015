"""Author-aware response-contingent visitors, not human evaluation."""
import json
from pach import Individual
from pach_answer_followthrough import AnswerFollowthroughVisit
from pach_reciprocal_interest import ReciprocalInterestVisit
VISITS=[
 ("Agnes","I have taken up painting.","I wanted to paint the light on the water.","How would you paint it?","I shall try that next time."),
 ("Edith","I work as a typesetter.","Correcting the proofs.","Would you read your own proofs?","Then we agree on that."),
 ("Frederick","I am a printer.","I enjoy the smell of ink.","Do you enjoy the smell of ink?","It reminds me of my father's shop."),
 ("Nora","I took up painting.","I wanted to paint the light on the water.","Have you ever painted outdoors?","I wondered whether you had."),
]
for cls in (AnswerFollowthroughVisit,ReciprocalInterestVisit):
 for name,opening,answer,q,follow in VISITS:
  v=cls(Individual(),name)
  def step(t):
   r,tr=v.turn(t)
   print(json.dumps(dict(arm=cls.__name__,visitor=name,turn=len(v.history),input=t,reply=r,trace=tr),ensure_ascii=False))
   return r,tr
  step(opening);step(answer);r,tr=step(q)
  if tr["route"]=="repair":step("I was asking about you.")
  else:step(follow)
  step("Good night.")
