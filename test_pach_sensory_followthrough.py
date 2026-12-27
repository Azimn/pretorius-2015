"""Regression coverage for the adjacent experimental-result rejoinder."""
import json
from pathlib import Path
import unittest

from pach import Individual
from pach_sensory_followthrough import SensoryFollowthroughVisit
from pach_sensory_inquiry import SensoryInquiryVisit

PROBES = Path(__file__).parent / "evaluation/evidence/2026-12-09-sensory-followthrough/probes.json"


class SensoryFollowthroughTests(unittest.TestCase):
    def test_matched_changes_are_licensed_not_facts(self):
        expected = {(k, t) for k in ("S1", "S2", "S3", "L1", "L2", "L3") for t in (3, 4)}
        expected |= {("N5", 3), ("N6", 3), ("N8", 3)}
        actual = set()
        for case, inputs in json.loads(PROBES.read_text()).items():
            old = SensoryInquiryVisit(Individual(), case)
            new = SensoryFollowthroughVisit(Individual(), case)
            for turn, prompt in enumerate(inputs, 1):
                with self.subTest(case=case, turn=turn):
                    base, base_trace = old.turn(prompt)
                    reply, trace = new.turn(prompt)
                    self.assertEqual(trace["calls"], 0)
                    if trace["route"] == "sensory_followthrough":
                        actual.add((case, turn))
                        self.assertEqual(base_trace["route"], "repair")
                        self.assertNotEqual(base, reply)
                        self.assertEqual(trace["report"]["source"], "visitor_report")
                        self.assertIs(trace["cause_confirmed"], False)
                        self.assertEqual(new.history[-1], (prompt, reply))
                    elif (case, turn) not in {("N5", 4), ("N6", 4), ("N8", 4), ("N8", 5)}:
                        self.assertEqual(base, reply)
                        self.assertEqual({k: v for k, v in base_trace.items() if k != "elapsed_ms"},
                                         {k: v for k, v in trace.items() if k != "elapsed_ms"})
                    else:
                        self.assertEqual(trace["route"], "repair")
        self.assertEqual(actual, expected)

    def test_result_must_match_active_control_and_one_turn_only(self):
        v = SensoryFollowthroughVisit(Individual(), "test")
        for prompt in ("I heard a faint tap from the cellar.", "Perhaps it was an echo.",
                       "Would curtains make a difference?"):
            v.turn(prompt)
        self.assertNotEqual(v.turn("It sounded sharper with the shelves empty.")[1]["route"],
                            "sensory_followthrough")
        self.assertNotEqual(v.turn("It sounded duller with the curtains drawn.")[1]["route"],
                            "sensory_followthrough")
        fresh = SensoryFollowthroughVisit(Individual(), "another")
        self.assertNotEqual(fresh.turn("It sounded duller with the curtains drawn.")[1]["route"],
                            "sensory_followthrough")

if __name__ == "__main__":
    unittest.main()
