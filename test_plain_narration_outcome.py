"""Regression for ordinary outcome wording, not a human evaluation."""
import unittest
from pach_narration import interpret
from pach_grounding import Focus

class PlainOutcome(unittest.TestCase):
    def test_contextual_outcomes(self):
        for opening, subject in (("I tested the chronometer.", "chronometer"),
                                 ("I adjusted the valve.", "valve")):
            first = interpret(opening)
            self.assertEqual(first.subject, subject)
            focus = Focus("narration:action", subject, first.speech, first.stage)
            for outcome in ("It failed.", "It worked.", "It jammed.", "It started."):
                with self.subTest(opening=opening, outcome=outcome):
                    result = interpret(outcome, first.speech, focus)
                    self.assertEqual(result.relation, "action_outcome")
                    self.assertEqual(result.subject, subject)
                    self.assertEqual(result.stage, "outcome")
            for control in ("The clock failed.", "It might have failed.", "He failed.",
                            'He said "It failed."', "It failed to impress me."):
                self.assertIsNone(interpret(control, first.speech, focus))
            self.assertIsNone(interpret("It failed.", "Good morning.", focus))
        self.assertIsNone(interpret("It failed."))

if __name__ == "__main__":
    unittest.main()
