import json
from pathlib import Path
import unittest
from pach import Individual
from pach_motivation import MotivationVisit
from pach_answer_followthrough import AnswerFollowthroughVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-answer-followthrough/cases.json").read_text())
TARGETS = {"water":3,"water-variation":3,"proof":3,"proof-variation":3,
           "press-smell":2,"press-scent":2,"repeat":3}

class AnswerFollowthroughTests(unittest.TestCase):
    def test_frozen_matches(self):
        for name, turns in CASES.items():
            a,b = MotivationVisit(Individual(),name), AnswerFollowthroughVisit(Individual(),name)
            for i, text in enumerate(turns,1):
                ar,at = a.turn(text)
                br,bt = b.turn(text)
                self.assertEqual(b.history[-1],(text,br))
                self.assertEqual(bt["calls"],0)
                if TARGETS.get(name)==i:
                    self.assertEqual(at["route"],"repair")
                    self.assertIn(bt["route"],("answer_followthrough","question_return"))
                    self.assertFalse(bt["verified_fact"])
                    self.assertEqual(bt["answer_source"],"visitor_statement")
                    if bt["route"]=="answer_followthrough":
                        self.assertEqual(bt["previous_answer"],b.history[-2][0])
                elif (name,i)!=("repeat",4):
                    self.assertEqual(ar,br)
                    for t in (at,bt):
                        t.pop("elapsed_ms",None)
                    self.assertEqual(at,bt)
    def test_binding_mutations(self):
        for origin,answer,follow in (("I have taken up painting.","I wanted to paint the light on the water.","It changes so quickly."),
                                     ("I am a printer.","Reading the proofs.","I missed one yesterday.")):
            for mutation in ("visitor","pair","length","fresh"):
                v=AnswerFollowthroughVisit(Individual(),"Nora")
                v.turn(origin)
                v.turn(answer)
                if mutation=="visitor": v.visitor="Clara"
                elif mutation=="pair": v.history[-1]=(v.history[-1][0],"changed")
                elif mutation=="length": v.history.insert(0,("changed","turn"))
                else: v=AnswerFollowthroughVisit(Individual(),"Clara")
                self.assertNotEqual(v.turn(follow)[1]["route"],"answer_followthrough")
