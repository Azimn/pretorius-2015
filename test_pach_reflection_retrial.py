import json
from pathlib import Path
import unittest

from pach import Individual
from pach_reflection_objection import ReflectionObjectionVisit
from pach_reflection_retrial import ReflectionRetrialVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-reflection-retrial/cases.json").read_text())
TARGETS = {"accept-0": "accept", "accept-1": "accept", "accept-2": "permission",
           "accept-3": "method", "decline": "decline", "negation": "decline", "repeat": "method"}


class ReflectionRetrialTests(unittest.TestCase):
    def test_matched(self):
        for name, inputs in CASES.items():
            a, b = ReflectionObjectionVisit(Individual(), name), ReflectionRetrialVisit(Individual(), name)
            for i, text in enumerate(inputs, 1):
                left, lt = a.turn(text)
                right, rt = b.turn(text)
                self.assertEqual(b.history[-1], (text, right))
                self.assertEqual(rt["calls"], 0)
                if name in TARGETS and i == 7:
                    self.assertEqual(lt["route"], "repair")
                    self.assertEqual(rt["route"], "reflection_retrial")
                    self.assertEqual(rt["stage"], "retrial_" + TARGETS[name])
                    self.assertEqual(rt["report"]["source"], "visitor_report")
                    self.assertFalse(rt["cause_confirmed"])
                    self.assertFalse(rt["trial_completed"])
                else:
                    self.assertNotEqual(rt["route"], "reflection_retrial")
                    for t in lt, rt:
                        t.pop("elapsed_ms", None)
                    self.assertEqual(lt, rt)
                    if not (name == "repeat" and i == 8):
                        self.assertEqual(left, right)

    def test_binding(self):
        for mutation in ("visitor", "history", "separate", "length"):
            v = ReflectionRetrialVisit(Individual(), "Agnes")
            for text in CASES["accept-0"][:6]:
                v.turn(text)
            if mutation == "visitor":
                v.visitor = "Edith"
            elif mutation == "history":
                v.history[-1] = ("altered report", v.history[-1][1])
            elif mutation == "length":
                v.history.insert(0, ("old input", "old reply"))
            else:
                v = ReflectionRetrialVisit(Individual(), "Edith")
            self.assertNotEqual(v.turn(CASES["accept-0"][6])[1]["route"], "reflection_retrial")
