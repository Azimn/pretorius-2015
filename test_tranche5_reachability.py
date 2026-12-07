"""Reachability checks for the fifth tranche: real turn dispatch, not regex counts."""
import json
import unittest
from pathlib import Path
from pach import Individual
from pach_private_life import PrivateLifeVisit

CASES=json.loads((Path(__file__).resolve().parent/"evaluation"/"tranche5_opening_cases.json").read_text(encoding="utf-8"))

class TrancheFiveReachability(unittest.TestCase):
    def test_each_opening_dispatches_to_its_topic(self):
        for case in CASES:
            with self.subTest(topic=case["topic"]):
                visit=PrivateLifeVisit(Individual(),"visitor")
                reply,trace=visit.turn(case["prompt"])
                self.assertEqual(trace["route"],"private_life")
                self.assertIn("private:"+case["topic"]+":opening",trace["retrieved"])
                self.assertEqual(trace["calls"],0)
                self.assertTrue(reply.strip())
    def test_each_opening_has_a_followup(self):
        for case in CASES:
            with self.subTest(topic=case["topic"]):
                visit=PrivateLifeVisit(Individual(),"visitor")
                visit.turn(case["prompt"])
                reply,trace=visit.turn("Tell me more.")
                self.assertIn("private:"+case["topic"]+":detail",trace["retrieved"])
                self.assertEqual(trace["calls"],0)

if __name__=="__main__":
    unittest.main()
