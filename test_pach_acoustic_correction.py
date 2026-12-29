import json
from pathlib import Path
import unittest

from pach import Individual
from pach_acoustic_correction import AcousticCorrectionVisit
from pach_sensory_followthrough import SensoryFollowthroughVisit

CASES = Path(__file__).parent / "evaluation/evidence/2026-12-10-acoustic-correction/cases.json"


class AcousticCorrectionTest(unittest.TestCase):
    def test_cases_and_adverse_controls(self):
        positive = {"Edith", "in_one_breath", "continuation", "brief", "denial"}
        cases = json.loads(CASES.read_text(encoding="utf-8"))
        for key, lines in cases.items():
            new = AcousticCorrectionVisit(Individual(), key)
            old = SensoryFollowthroughVisit(Individual(), key)
            hit = []
            for i, text in enumerate(lines, 1):
                reply, trace = new.turn(text)
                base, baseline = old.turn(text)
                with self.subTest(case=key, turn=i):
                    self.assertEqual(trace["calls"], 0)
                    if trace["route"] == "acoustic_correction":
                        hit.append(i)
                        self.assertEqual(baseline["route"], "repair")
                        self.assertEqual(trace["report"]["source"], "visitor_report")
                        self.assertFalse(trace["cause_confirmed"])
                        self.assertFalse(trace["heard_separate_return"])
                        self.assertEqual(trace["continuous_sound_reported"],
                                         key not in {"brief", "denial"})
                        self.assertNotIn("?", reply)
                        self.assertEqual(new.history[-1], (text, reply))
                    else:
                        self.assertEqual((reply, trace["route"]), (base, baseline["route"]))
            self.assertEqual(hit, [5] if key in positive else [], key)

    def test_correction_cannot_fire_twice(self):
        v = AcousticCorrectionVisit(Individual(), "repeat")
        case = json.loads(CASES.read_text(encoding="utf-8"))["brief"]
        for line in case[:-1]:
            v.turn(line)
        self.assertEqual(v.turn(case[-1])[1]["route"], "acoustic_correction")
        self.assertNotEqual(v.turn(case[-1])[1]["route"], "acoustic_correction")
