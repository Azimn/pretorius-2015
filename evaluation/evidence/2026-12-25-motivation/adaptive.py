import json
from pach import Individual
from pach_missed_answer import MissedAnswerVisit
from pach_motivation import MotivationVisit

# Author-aware visitor policy: after a missed answer explicitly correct,
# otherwise leave. A retry uses an established answer class.
visitors=[
 ("Edith","I am a printer.","I like the press.","Reading the proofs."),
 ("Rosa","I have taken up painting.","My sister gave me some paints.","My sister recommended it."),
 ("Agnes","I took up painting.","The evenings are long.","I liked the colours in the garden."),
 ("Henry","I work as a printer.","I enjoy printing impressions.","Setting type by hand."),
 ("Nora","I have taken to painting.","I like painting landscapes.","I wanted to paint the light on the water."),
 ("Clara","I have taken up painting.","The smell of the oil appealed to me.","My sister recommended it."),
]
for cls in (MissedAnswerVisit,MotivationVisit):
 for name,origin,answer,retry in visitors:
  v=cls(Individual(),name)
  def speak(text):
   reply,trace=v.turn(text)
   print(json.dumps({"arm":cls.__name__,"visitor":name,"turn":len(v.history),"input":text,"reply":reply,"trace":trace}))
   return trace
  speak(origin)
  t=speak(answer)
  if t["route"]=="repair":
   t=speak("I was answering your question.")
   if t["route"]=="missed_answer_correction": speak(retry)
  speak("Good night.")
