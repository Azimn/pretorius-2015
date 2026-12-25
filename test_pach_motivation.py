import json
from pathlib import Path
import unittest
from pach import Individual
from pach_missed_answer import MissedAnswerVisit
from pach_motivation import MotivationVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-motivation/cases.json").read_text())
EXPECTED = {k: 2 for k in ("press","press-short","press-variation","gift","brushes",
                          "gift-variant","evenings","evenings-variant","landscape",
                          "landscape-variant","repeat")}
EXPECTED["retry"] = 4

class MotivationTests(unittest.TestCase):
    def test_matched_visits(self):
        for name, inputs in CASES.items():
            a, b = MissedAnswerVisit(Individual(), name), MotivationVisit(Individual(), name)
            for i, text in enumerate(inputs, 1):
                ar, at = a.turn(text)
                br, bt = b.turn(text)
                self.assertEqual(b.history[-1], (text,br))
                self.assertEqual(bt["calls"], 0)
                if EXPECTED.get(name) == i:
                    self.assertEqual(at["route"], "repair")
                    self.assertEqual(bt["route"], "question_return")
                    self.assertFalse(bt["verified_fact"])
                    self.assertEqual(bt["answer_source"],"visitor_statement")
                    self.assertEqual(bt["question"],b.history[-2][1])
                else:
                    for t in at,bt:
                        t.pop("elapsed_ms",None)
                    self.assertEqual(at,bt)
                    if (name,i) != ("repeat",3):
                        self.assertEqual(ar,br)
    def test_binding(self):
        for origin,answer in (("I am a printer.","I prefer the press."),
                              ("I have taken up painting.","My aunt gave me a paint box.")):
            for mutation in ("visitor","pair","length","fresh"):
                v=MotivationVisit(Individual(),"Agnes")
                v.turn(origin)
                if mutation=="visitor": v.visitor="Edith"
                elif mutation=="pair": v.history[-1]=("changed",v.history[-1][1])
                elif mutation=="length": v.history.insert(0,("changed","turn"))
                else: v=MotivationVisit(Individual(),"Edith")
                self.assertNotEqual(v.turn(answer)[1]["route"],"question_return")
