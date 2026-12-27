"""Author-aware visitor response-contingent continuation."""
import json
from pach import Individual
from pach_reciprocal_interest import ReciprocalInterestVisit
from pach_reciprocal_closure import ReciprocalClosureVisit
VISITS=[
 ("Ada","I took up painting.","I wanted to paint the light on the water.","How would you paint it?","I shall try that."),
 ("Edith","I work as a typesetter.","Correcting the proofs.","Would you read your own proofs?","I quite agree with you."),
 ("Fred","I am a printer.","I prefer the press.","Do you know much about printing?","I disagree."),
 ("Nora","I have taken up painting.","I wanted to paint the light on the water.","How would you paint it?","But what if I prefer the clouds?"),
]
for cls in (ReciprocalInterestVisit,ReciprocalClosureVisit):
 for name,opening,answer,q,follow in VISITS:
  v=cls(Individual(),name)
  def step(t):
   r,tr=v.turn(t)
   print(json.dumps(dict(arm=cls.__name__,visitor=name,turn=len(v.history),input=t,reply=r,trace=tr),ensure_ascii=False))
   return r,tr
  step(opening);step(answer);step(q);r,tr=step(follow)
  if tr["route"]=="repair":step("I was responding to what you said.")
  step("Good night.")
