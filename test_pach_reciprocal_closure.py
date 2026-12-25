import json
from pathlib import Path
import unittest
from pach import Individual
from pach_reciprocal_interest import ReciprocalInterestVisit
from pach_reciprocal_closure import ReciprocalClosureVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-reciprocal-closure/cases.json").read_text())
TARGETS={"method-try":"stated_intent","method-try2":"stated_intent","method-agree":"agreement",
"proof-agree":"agreement","proof-agree2":"agreement","ink-agree":"agreement","press-agree":"agreement",
"paint-agree":"agreement","method-disagree":"disagreement","press-disagree":"disagreement",
"proof-disagree":"disagreement","repeat":"agreement","method-retraction":"declines_method"}
class ReciprocalClosureTests(unittest.TestCase):
    def test_frozen(self):
        for name,turns in CASES.items():
            a,b=ReciprocalInterestVisit(Individual(),name),ReciprocalClosureVisit(Individual(),name)
            for i,text in enumerate(turns,1):
                ar,at=a.turn(text);br,bt=b.turn(text)
                self.assertEqual(b.history[-1],(text,br))
                self.assertEqual(bt["calls"],0)
                if name in TARGETS and i==4:
                    self.assertEqual(at["route"],"repair")
                    self.assertEqual(bt["route"],"reciprocal_closure")
                    self.assertEqual(bt["stance"],TARGETS[name])
                    self.assertFalse(bt["verified_fact"])
                    self.assertFalse(bt["commitment_created"])
                    self.assertEqual((bt["previous_question"],bt["basis_reply"]),b.history[-2])
                elif (name,i)!=("repeat",5):
                    self.assertEqual(ar,br)
                    for t in (at,bt):t.pop("elapsed_ms",None)
                    self.assertEqual(at,bt)
    def test_binding(self):
        for origin,answer,q,follow in (
              ("I am a printer.","Reading the proofs.","Do you read proofs yourself?","I agree with you."),
              ("I have taken up painting.","I wanted to paint the light on the water.","How would you paint it?","I shall try that next time.")):
            for mutation in ("visitor","pair","length","fresh"):
                v=ReciprocalClosureVisit(Individual(),"Ada")
                v.turn(origin);v.turn(answer);v.turn(q)
                if mutation=="visitor":v.visitor="Clara"
                elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                elif mutation=="length":v.history.insert(0,("extra","turn"))
                else:v=ReciprocalClosureVisit(Individual(),"Clara")
                self.assertNotEqual(v.turn(follow)[1]["route"],"reciprocal_closure")
