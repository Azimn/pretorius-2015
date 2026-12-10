"""Development regression for direct evidence questions, not a held-out evaluation."""
import unittest
from test_sustained_public_initiative import Visit

class DirectConsensus(unittest.TestCase):
    def test_direct_and_followup(self):
        for question in ("Is popularity evidence?", "Does popularity prove anything?",
                         "Does widespread agreement make a theory true?"):
            with self.subTest(question=question):
                v = Visit()
                reply, trace = v.turn(question)
                self.assertEqual(trace.get("initiative_kind"), "reactive")
                self.assertIn("conviction for evidence", reply)
                self.assertNotIn("Remember", reply)
                self.assertEqual(trace.get("calls"), 0)
                reply, trace = v.turn("What would persuade you?")
                self.assertEqual(trace.get("initiative_kind"), "followup")
                self.assertIn("repeated", reply)
                self.assertEqual(trace.get("calls"), 0)

    def test_ownership(self):
        for question in ('He asked, "Is popularity evidence?"',
                         "I am not asking whether popularity is evidence.",
                         "My brother wonders whether popularity is evidence.",
                         "Is popularity evidence? I would rather not discuss it.",
                         "What is the time?"):
            with self.subTest(question=question):
                v = Visit()
                self.assertNotEqual(v.turn(question)[1].get("initiative_kind"), "reactive")
                self.assertNotEqual(v.turn("What would persuade you?")[1].get("initiative_kind"), "followup")
