import json
from pathlib import Path
import unittest
from pach import Individual
from pach_answer_followthrough import AnswerFollowthroughVisit
from pach_reciprocal_interest import ReciprocalInterestVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-reciprocal-interest/cases.json").read_text())
TARGETS={"paint","paint-alt","method","method-alt","ink","ink-alt","proof","proof-alt","press","press-alt","repeat"}
class ReciprocalInterestTests(unittest.TestCase):
    def test_frozen(self):
        for name,turns in CASES.items():
            a,b=AnswerFollowthroughVisit(Individual(),name),ReciprocalInterestVisit(Individual(),name)
            for i,text in enumerate(turns,1):
                ar,at=a.turn(text);br,bt=b.turn(text)
                self.assertEqual(b.history[-1],(text,br))
                self.assertEqual(bt["calls"],0)
                if name in TARGETS and i==3:
                    self.assertEqual(at["route"],"repair")
                    self.assertEqual(bt["route"],"reciprocal_interest")
                    self.assertEqual(bt["answer_source"],"authored_opinion")
                    self.assertFalse(bt["verified_fact"])
                    self.assertEqual(bt["previous_answer"],b.history[-2][0])
                elif (name,i)!=("repeat",4):
                    self.assertEqual(ar,br)
                    for t in (at,bt): t.pop("elapsed_ms",None)
                    self.assertEqual(at,bt)
    def test_binding(self):
        for origin,answer,q in (("I am a printer.","Reading the proofs.","Do you read proofs yourself?"),
                                ("I have taken up painting.","I wanted to paint the light on the water.","Do you ever paint?")):
            for mutation in ("visitor","pair","length","fresh"):
                v=ReciprocalInterestVisit(Individual(),"Agnes")
                v.turn(origin);v.turn(answer)
                if mutation=="visitor":v.visitor="Clara"
                elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                elif mutation=="length":v.history.insert(0,("extra","turn"))
                else:v=ReciprocalInterestVisit(Individual(),"Clara")
                self.assertNotEqual(v.turn(q)[1]["route"],"reciprocal_interest")
