"""Author-aware scripted visitors choose follow-up from observed reply, not mode."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from pach import Individual
from pach_label_evidence import LabelEvidenceVisit
from pach_question_return import QuestionReturnVisit

scenes = (
    ("Isabel","I have taken up painting.","What drew you to it in the first place?",
     "I wanted to paint the light on the water.","elusive subject","It changes so quickly."),
    ("Arthur","I work as a typesetter.","What part of the work do you like best?",
     "Reading the proofs.","missing word","I missed one yesterday."),
    ("Ernest","I am a printer.","What part of the work do you like best?",
     "I prefer working at the press.","\0","Thank you."),
    ("Lucy","I took up painting.","What drew you to it in the first place?",
     "My aunt gave me a paint box.","\0","Thank you."),
)
for cls in (LabelEvidenceVisit,QuestionReturnVisit):
    for name, opening, question, answer, cue, next_turn in scenes:
        visit=cls(Individual(),name)
        def turn(q):
            r,t=visit.turn(q)
            print(json.dumps({"mode":cls.__name__,"visitor":name,"input":q,"reply":r,"trace":t}))
            return r
        r=turn(opening)
        r=turn(answer if r==question else "Good night.")
        r=turn(next_turn if cue in r else "I was answering your question.")
        turn("Good night.")
