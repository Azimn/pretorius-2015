import json
from pathlib import Path
import unittest
from pach import Individual
from pach_label_evidence import LabelEvidenceVisit
from pach_reflection_retrial_result import ReflectionRetrialResultVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-label-evidence/cases.json").read_text())
FULL = {"jar-match", "parts-match", "jar-other-wording", "parts-other-wording",
        "jar-mismatch", "parts-mismatch", "loose-jar", "loose-parts", "repeat"}
FIRST = FULL | {"wrong-link", "later-detour", "hypothetical-link", "quoted-link"}
CHANGE = {"jar-match", "parts-match", "jar-other-wording", "parts-other-wording", "repeat"}

class LabelEvidenceTests(unittest.TestCase):
    def test_actual_visits(self):
        for name, turns in CASES.items():
            a, b = ReflectionRetrialResultVisit(Individual(), name), LabelEvidenceVisit(Individual(), name)
            for i, text in enumerate(turns, 1):
                ar, at = a.turn(text)
                br, bt = b.turn(text)
                self.assertEqual(b.history[-1], (text, br))
                self.assertEqual(bt["calls"], 0)
                if (name in FIRST and i == 2) or (name in FULL and i == 3):
                    self.assertEqual(at["route"], "repair")
                    self.assertEqual(bt["route"], "label_evidence")
                    self.assertEqual(bt["label_report"], turns[1])
                    self.assertEqual(bt["original_opinion_input"], turns[0])
                    self.assertEqual(bt["register_report"], text if i == 3 else None)
                    self.assertEqual(bt["recommendation_reconsidered"], name in CHANGE and i == 3)
                    self.assertFalse(bt["identification_verified"])
                    self.assertEqual(bt["outcome_source"], "visitor_report")
                else:
                    for t in at, bt:
                        t.pop("elapsed_ms", None)
                    self.assertEqual(at, bt)
                    if name not in FIRST or i <= 2 or bt["route"] != "repair":
                        self.assertEqual(ar, br)

    def test_binding(self):
        for stage in (1, 2):
            for mutation in ("visitor", "pair", "length", "fresh"):
                v = LabelEvidenceVisit(Individual(), "Agnes")
                for text in CASES["jar-match"][:stage]:
                    v.turn(text)
                if mutation == "visitor":
                    v.visitor = "Edith"
                elif mutation == "pair":
                    v.history[-1] = ("altered", v.history[-1][1])
                elif mutation == "length":
                    v.history.insert(0, ("different", "turn"))
                else:
                    v = LabelEvidenceVisit(Individual(), "Edith")
                self.assertNotEqual(v.turn(CASES["jar-match"][stage])[1]["route"], "label_evidence")
