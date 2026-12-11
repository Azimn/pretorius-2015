"""Exercise real narration through competition; no mocked recognition or speech.

Development regression, not independent conversation quality evidence.
"""
import unittest
from pach_response_selection import choose_public

class NarrationCompetitionFocusTest(unittest.TestCase):
    def select(self, raw, previous="", focus=None):
        return choose_public(raw, previous, focus, None, [])

    def test_action_and_outcome(self):
        for opening in ("I tested the chronometer.", "I examined the pendulum.",
                        "I adjusted the valve."):
            with self.subTest(opening=opening):
                hits, move, audit = self.select(opening)
                self.assertIsNotNone(hits)
                self.assertIsNone(move)
                hit = hits[-1]
                self.assertEqual(hit.key, "narration:action")
                self.assertEqual(hit.act, "statement")
                self.assertEqual(hit.focus.spoken, hit.speech)
                follow, _, _ = self.select("It still failed.", hit.speech, hit.focus)
                self.assertIsNotNone(follow)
                self.assertEqual(follow[-1].key, "narration:action_outcome")
                self.assertEqual(follow[-1].focus.subject, hit.focus.subject)
                self.assertEqual(follow[-1].focus.stage, "outcome")

    def test_stale_focus_does_not_license_outcome(self):
        hits, _, _ = self.select("I tested the chronometer.")
        hit = hits[-1]
        for previous, focus in (("A different subject.", hit.focus), ("", None)):
            follow, _, _ = self.select("It still failed.", previous, focus)
            self.assertFalse(any(h.key == "narration:action_outcome" for h in follow or ()))

    def test_ownership_and_negation(self):
        for raw in ('He tested the chronometer.', 'I did not test the chronometer.',
                    'He said "I tested the chronometer."',
                    'Suppose I tested the chronometer.', 'The weather is pleasant.'):
            with self.subTest(raw=raw):
                hits, _, _ = self.select(raw)
                self.assertFalse(any(h.key == "narration:action" for h in hits or ()))

if __name__ == "__main__":
    unittest.main()
