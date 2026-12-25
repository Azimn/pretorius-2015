import json
import unittest
from pathlib import Path

from pach import Individual
from pach_movement_ellipsis import MovementEllipsisVisit
from pach_position_loss import PositionLossVisit


class PositionLossTests(unittest.TestCase):
    def test_frozen_cases(self):
        cases = json.loads(Path("evaluation/evidence/2026-12-24-position-loss/cases.json").read_text())
        positives = {"vanished", "disappeared", "gone", "angle", "repeat"}
        for name, turns in cases.items():
            with self.subTest(name=name):
                a, b = (cls(Individual(), name) for cls in (MovementEllipsisVisit, PositionLossVisit))
                for ix, text in enumerate(turns, 1):
                    left, lt = a.turn(text)
                    right, rt = b.turn(text)
                    self.assertEqual(b.history[-1], (text, right))
                    self.assertEqual(rt["calls"], 0)
                    if name in positives and ix == 4:
                        self.assertEqual(lt["route"], "repair")
                        self.assertEqual(rt["route"], "sensory_followthrough")
                        self.assertEqual(rt["stage"], "reported_result")
                        self.assertEqual(rt["experimental_control"], "position")
                        self.assertEqual(rt["report"]["source"], "visitor_report")
                        self.assertEqual(rt["report"]["modality"], "light")
                        self.assertFalse(rt["cause_confirmed"])
                    else:
                        lt.pop("elapsed_ms", None)
                        rt.pop("elapsed_ms", None)
                        self.assertEqual(lt, rt)
                        if not (name == "repeat" and ix == 5):
                            self.assertEqual(left, right)

    def test_cross_visit_not_admitted(self):
        a, b = (PositionLossVisit(Individual(), name) for name in ("Agnes", "Edith"))
        for text in ("I saw a white light in the window, Doctor.",
                     "Perhaps it was a reflection, Doctor.",
                     "What if I changed where I stood, Doctor?"):
            a.turn(text)
        _, trace = b.turn("It vanished when I stepped sideways.")
        self.assertEqual(trace["route"], "repair")
