import json
from pathlib import Path
import unittest
from pach import Individual
from pach_question_return import QuestionReturnVisit
from pach_missed_answer import MissedAnswerVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-missed-answer/cases.json").read_text())
ACKS = {"Eleanor", "Nora", "press", "painting", "duplicate", "answer-detour", "negative-answer", "unknown-retry"}
RETURNS = {"Eleanor", "Nora", "press", "painting"}

class MissedAnswerTests(unittest.TestCase):
    def test_cases(self):
        for name, turns in CASES.items():
            a, b = QuestionReturnVisit(Individual(), name), MissedAnswerVisit(Individual(), name)
            for i, text in enumerate(turns, 1):
                ar, at = a.turn(text)
                br, bt = b.turn(text)
                self.assertEqual(b.history[-1], (text, br))
                self.assertEqual(bt["calls"], 0)
                if i == 3 and name in ACKS:
                    self.assertEqual(bt["route"], "missed_answer_correction")
                    self.assertEqual(bt["question"], b.history[-3][1])
                    self.assertEqual(bt["missed_answer"], turns[i-2])
                    self.assertFalse(bt["verified_fact"])
                    self.assertEqual(at["route"], "repair")
                elif i == 4 and name in RETURNS:
                    self.assertEqual(bt["route"], "question_return")
                    self.assertEqual(bt["question"], b.history[-2][1])
                    self.assertFalse(bt["verified_fact"])
                else:
                    for t in at, bt:
                        t.pop("elapsed_ms", None)
                    self.assertEqual(at, bt)
                    if name not in ACKS or i < 3 or bt["route"] != "repair":
                        self.assertEqual(ar, br)
    def test_binding_both_stages(self):
        for moment in (1, 2):
            for mutation in ("visitor", "pair", "length", "fresh"):
                v = MissedAnswerVisit(Individual(), "Agnes")
                v.turn("I am a printer.")
                if moment == 2:
                    v.turn("I prefer working at the press.")
                if mutation == "visitor":
                    v.visitor = "Edith"
                elif mutation == "pair":
                    v.history[-1] = ("changed", v.history[-1][1])
                elif mutation == "length":
                    v.history.insert(0, ("different", "turn"))
                else:
                    v = MissedAnswerVisit(Individual(), "Agnes")
                if moment == 1:
                    v.turn("I prefer working at the press.")
                self.assertNotEqual(v.turn("I was answering your question.")[1]["route"], "missed_answer_correction")
