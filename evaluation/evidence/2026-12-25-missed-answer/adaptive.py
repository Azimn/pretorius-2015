import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_question_return import QuestionReturnVisit
from pach_missed_answer import MissedAnswerVisit

# Author-aware, response contingent; not a human blind evaluation.
cases = [
 ("Hugh", "I am a printer.", "I prefer the iron press.", "Reading the proofs."),
 ("Ada", "I have taken up painting.", "The river near our home inspired me.", "I liked the colours in the garden."),
 ("Louise", "I took up painting.", "My neighbour lent me brushes.", "Because the evenings are long."),
 ("Arthur", "I work as a printer.", "I like the printing press.", "I like the wages."),
]
for cls in (QuestionReturnVisit, MissedAnswerVisit):
 for name, opening, first, retry in cases:
  v=cls(Individual(), name)
  def say(q):
   reply, trace=v.turn(q)
   print(json.dumps(dict(arm=cls.__name__,visitor=name,input=q,reply=reply,trace=trace),ensure_ascii=False))
   return reply,trace
  _, t=say(opening)
  _, t=say(first)
  if t["route"]=="repair":
   _, t=say("I was answering your question.")
   if t["route"]=="missed_answer_correction":
    say(retry)
   else:
    say("Never mind.")
  else:
   say("Good night.")
