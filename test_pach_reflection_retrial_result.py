import json
from pathlib import Path
import unittest
from pach import Individual
from pach_reflection_retrial import ReflectionRetrialVisit
from pach_reflection_retrial_result import ReflectionRetrialResultVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-reflection-retrial-result/cases.json").read_text())
FORWARD = {"same", "different", "forward-variant", "forward-only", "return-detour",
           "return-quote", "return-future", "return-question", "return-repeat",
           "return-other", "return-compound"}
RETURN = {"same": "stayed", "different": "returned", "forward-variant": "stayed", "return-repeat": "stayed"}


class ReflectionRetrialResultTests(unittest.TestCase):
    def test_matched(self):
        for name, inputs in CASES.items():
            a, b = ReflectionRetrialVisit(Individual(), name), ReflectionRetrialResultVisit(Individual(), name)
            for i, text in enumerate(inputs, 1):
                left, lt = a.turn(text)
                right, rt = b.turn(text)
                self.assertEqual(b.history[-1], (text, right))
                self.assertEqual(rt["calls"], 0)
                if (name in FORWARD and i == 8) or (name in RETURN and i == 9):
                    self.assertEqual(lt["route"], "repair")
                    self.assertEqual(rt["route"], "reflection_retrial_result")
                    self.assertEqual(rt["outcome_source"], "visitor_report")
                    self.assertFalse(rt["independently_verified"])
                    self.assertFalse(rt["cause_confirmed"])
                    self.assertFalse(rt["trial_completed"])
                    self.assertEqual(rt["retrial_forward_report"], inputs[7])
                    self.assertEqual(rt["retrial_report_complete"], i == 9)
                    self.assertEqual(rt["retrial_return_outcome"], RETURN[name] if i == 9 else None)
                    self.assertEqual(rt["retrial_return_report"], text if i == 9 else None)
                else:
                    self.assertNotEqual(rt["route"], "reflection_retrial_result")
                    for t in lt, rt:
                        t.pop("elapsed_ms", None)
                    self.assertEqual(lt, rt)
                    if not (name in FORWARD and i > 8 and rt["route"] == "repair"):
                        self.assertEqual(left, right)

    def test_binding_at_both_stages(self):
        for stage in (7, 8):
            for mutation in ("visitor", "history", "separate", "length"):
                v = ReflectionRetrialResultVisit(Individual(), "Agnes")
                for text in CASES["same"][:stage]:
                    v.turn(text)
                if mutation == "visitor":
                    v.visitor = "Edith"
                elif mutation == "history":
                    v.history[-1] = ("altered report", v.history[-1][1])
                elif mutation == "length":
                    v.history.insert(0, ("old input", "old reply"))
                else:
                    v = ReflectionRetrialResultVisit(Individual(), "Edith")
                self.assertNotEqual(v.turn(CASES["same"][stage])[1]["route"], "reflection_retrial_result")
