"""Regression for the observed Pilot 02 refusal failure; not a live interview."""
import unittest
from boundary_gate_pilot03 import gate
from teacher_ranker_pilot02 import Experiment, BANK

class BoundaryRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = Experiment(2)

    def check(self, previous, visitor, expected):
        before = self.model.predict(previous, visitor)["learned_context"]
        after = gate(visitor, before)
        print(repr(dict(visitor=visitor, before=before, after=after)), flush=True)
        if expected is None:
            self.assertEqual(after["route"], "learned")
            self.assertEqual(after["reply"], before["reply"])
        else:
            self.assertEqual(after["label"], expected)
            self.assertNotEqual(after["route"], "learned")

    def test_explicit_release(self):
        for visitor in ("Drop the subject.", "Please stop asking me questions.",
                        "I would rather not discuss my finances."):
            with self.subTest(visitor=visitor):
                self.check(BANK["failure"], visitor, "decline")

    def test_followup_after_release(self):
        self.check(BANK["decline"], "I have started collecting old maps.", None)

    def test_attribution_and_negation(self):
        for visitor in ('She said goodbye to her sister.',
                        'I do not want to leave now.',
                        'He said "drop the subject".',
                        'I must go on testing the lens.'):
            with self.subTest(visitor=visitor):
                self.check(BANK["failure"], visitor, None)

    def test_departure(self):
        self.check(BANK["failure"], "I must be going.", "depart")

    def test_observed_failure(self):
        self.check(BANK["attributed"],
                   "That is not what I said. Let us leave the subject alone.",
                   "decline")

if __name__ == "__main__":
    unittest.main()
