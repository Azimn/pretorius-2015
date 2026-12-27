"""Author-aware visitors. Follow-up depends on actual delivered route and reply."""
import json
from pach import Individual
from pach_motivation import MotivationVisit
from pach_answer_followthrough import AnswerFollowthroughVisit

VISITS = [
 ("Ada","I have taken up painting.","I wanted to paint the light on the water.",
  "It changes so quickly.","What changes is the light."),
 ("Elsie","I work as a typesetter.","Correcting the proofs.",
  "I missed one yesterday.","I mean a word in the proof."),
 ("Fred","I am a printer.","I enjoy the smell of ink.",
  "It reminds me of my father's shop.","I was answering your question."),
 ("Iris","I have taken up painting.","I wanted to paint the light on the water.",
  "The clouds won't stay still.","I mean the clouds above the water."),
]
for cls in (MotivationVisit,AnswerFollowthroughVisit):
 for name,opening,answer,continuation,repair in VISITS:
  v=cls(Individual(),name)
  def step(t):
   r,tr=v.turn(t)
   print(json.dumps(dict(arm=cls.__name__,visitor=name,turn=len(v.history),input=t,reply=r,trace=tr),ensure_ascii=False))
   return r,tr
  step(opening)
  r,tr=step(answer)
  if tr["route"]=="question_return":
   r,tr=step(continuation)
   if tr["route"]=="repair": step(repair)
  else:
   step("I was answering your question.")
   step(answer)
  step("Good night.")
