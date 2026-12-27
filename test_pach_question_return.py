import json
from pathlib import Path
import unittest
from pach import Individual
from pach_label_evidence import LabelEvidenceVisit
from pach_question_return import QuestionReturnVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-question-return/cases.json").read_text())
EXPECTED = {"Eleanor":3, "Nora":2, "printer-proof":2, "typesetter":2,
            "painting-flowers":2, "painting-light":2, "printer-repeat":2,
            "painter-repeat":2, "other-part":2, "other-reason":2}

class QuestionReturnTests(unittest.TestCase):
    def test_actual_visits(self):
        for name, turns in CASES.items():
            a, b = LabelEvidenceVisit(Individual(), name), QuestionReturnVisit(Individual(), name)
            for i, text in enumerate(turns, 1):
                ar, at = a.turn(text)
                br, bt = b.turn(text)
                self.assertEqual(b.history[-1], (text, br))
                self.assertEqual(bt["calls"], 0)
                if EXPECTED.get(name) == i:
                    self.assertEqual(at["route"], "repair")
                    self.assertEqual(bt["route"], "question_return")
                    self.assertEqual(bt["answer_source"], "visitor_statement")
                    self.assertFalse(bt["verified_fact"])
                    self.assertEqual(bt["origin"], turns[i-2])
                    self.assertEqual(bt["question"], b.history[-2][1])
                else:
                    for t in at, bt:
                        t.pop("elapsed_ms", None)
                    self.assertEqual(at, bt)
                    if name not in EXPECTED or i <= EXPECTED[name] or bt["route"] != "repair":
                        self.assertEqual(ar, br)

    def test_binding(self):
        for origin, answer in (("I am a printer.", "Setting the type by hand."),
                               ("I have taken up painting.", "I liked the colours in the garden.")):
            for mutation in ("visitor", "pair", "length", "fresh"):
                v = QuestionReturnVisit(Individual(), "Agnes")
                v.turn(origin)
                if mutation == "visitor":
                    v.visitor = "Edith"
                elif mutation == "pair":
                    v.history[-1] = ("changed", v.history[-1][1])
                elif mutation == "length":
                    v.history.insert(0, ("different", "turn"))
                else:
                    v = QuestionReturnVisit(Individual(), "Edith")
                self.assertNotEqual(v.turn(answer)[1]["route"], "question_return")

    def test_only_matching_delivered_question(self):
        v = QuestionReturnVisit(Individual(), "Agnes")
        v.turn("I am a printer.")
        v.turn("May I sit down?")
        reply, trace = v.turn("I am a printer.")
        self.assertEqual(reply, "Do you still find the work interesting?")
        self.assertNotEqual(v.turn("Setting the type by hand.")[1]["route"], "question_return")
