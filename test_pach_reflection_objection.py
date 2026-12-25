import json
from pathlib import Path
import unittest

from pach import Individual
from pach_position_return import PositionReturnVisit
from pach_reflection_objection import ReflectionObjectionVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-24-reflection-objection/cases.json").read_text())
TARGETS = {**{f"positive-{i}": "stayed" for i in range(4)},
           "return-objection": "returned", "repeat": "stayed"}

class ReflectionObjectionTests(unittest.TestCase):
    def test_matched(self):
        for name, inputs in CASES.items():
            a, b = PositionReturnVisit(Individual(), name), ReflectionObjectionVisit(Individual(), name)
            for i, text in enumerate(inputs, 1):
                left, lt = a.turn(text)
                right, rt = b.turn(text)
                self.assertEqual(b.history[-1], (text, right))
                self.assertEqual(rt["calls"], 0)
                if name in TARGETS and i == 6:
                    self.assertEqual(lt["route"], "repair")
                    self.assertEqual(rt["route"], "reflection_objection")
                    self.assertEqual(rt["return_outcome"], TARGETS[name])
                    self.assertEqual(rt["report"]["source"], "visitor_report")
                    self.assertFalse(rt["cause_confirmed"])
                else:
                    self.assertNotEqual(rt["route"], "reflection_objection")
                    for t in lt, rt: t.pop("elapsed_ms", None)
                    self.assertEqual(lt, rt)
                    if not (name == "repeat" and i == 7):
                        self.assertEqual(left, right)

    def test_binding(self):
        for mutation in ("visitor", "history", "separate"):
            v = ReflectionObjectionVisit(Individual(), "Agnes")
            for text in CASES["positive-0"][:5]: v.turn(text)
            if mutation == "visitor": v.visitor = "Edith"
            elif mutation == "history": v.history[-1] = ("altered report", v.history[-1][1])
            else: v = ReflectionObjectionVisit(Individual(), "Edith")
            self.assertNotEqual(v.turn(CASES["positive-0"][5])[1]["route"], "reflection_objection")
