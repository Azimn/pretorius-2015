import json
from pathlib import Path
import unittest
from pach import Individual
from pach_position_loss import PositionLossVisit
from pach_position_return import PositionReturnVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-24-position-return/cases.json").read_text())
TARGETS = {"return":"returned", "return2":"returned", "still":"stayed", "still2":"stayed", "repeat":"returned"}

class PositionReturnTests(unittest.TestCase):
    def test_matched(self):
        for name, inputs in CASES.items():
            a, b = PositionLossVisit(Individual(), name), PositionReturnVisit(Individual(), name)
            for i, text in enumerate(inputs, 1):
                left, lt = a.turn(text)
                right, rt = b.turn(text)
                self.assertEqual(b.history[-1], (text, right))
                self.assertEqual(rt["calls"], 0)
                if name in TARGETS and i == 5:
                    self.assertEqual(lt["route"], "repair")
                    self.assertEqual(rt["route"], "position_return")
                    self.assertEqual(rt["return_outcome"], TARGETS[name])
                    self.assertEqual(rt["report"]["source"], "visitor_report")
                    self.assertFalse(rt["cause_confirmed"])
                else:
                    self.assertNotEqual(rt["route"], "position_return")
                    for t in lt, rt: t.pop("elapsed_ms", None)
                    self.assertEqual(lt, rt)
                    if not (name == "repeat" and i == 6):
                        self.assertEqual(left, right)
    def test_binding(self):
        for mutation in ("visitor", "history", "separate"):
            with self.subTest(mutation=mutation):
                v = PositionReturnVisit(Individual(), "Agnes")
                for text in CASES["return"][:4]: v.turn(text)
                if mutation == "visitor": v.visitor = "Edith"
                elif mutation == "history": v.history[-1] = ("different report", v.history[-1][1])
                else: v = PositionReturnVisit(Individual(), "Edith")
                self.assertNotEqual(v.turn(CASES["return"][4])[1]["route"], "position_return")
