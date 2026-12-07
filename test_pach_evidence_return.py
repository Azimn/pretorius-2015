import unittest

from pach import Individual
from pach_evidence_return import EvidenceReturnVisit
from pach_opinions500 import OpinionBankVisit


class EvidenceReturnTests(unittest.TestCase):
    def setUp(self):
        self.visit = EvidenceReturnVisit(Individual(), "Ada")

    def turn(self, text):
        reply, trace = self.visit.turn(text)
        self.assertEqual(self.visit.history[-1], (text, reply))
        self.assertEqual(trace["calls"], 0)
        return reply, trace

    def test_two_different_objects_bind_same_question_differently(self):
        for subject, other in (("silver spring", "brass latch"), ("brass latch", "silver spring")):
            with self.subTest(subject=subject):
                self.setUp()
                self.turn("The brass latch slipped, but the silver spring held.")
                self.turn("May I sit?")
                line, trace = self.turn(f"Back to the {subject}.")
                self.assertIn(subject, line)
                self.assertNotIn(other, line)
                self.assertEqual(trace["resumed_subject"], subject)
                next_line, _ = self.turn("What would you look at next?")
                self.assertIn(subject, next_line)

    def test_resumption_retains_visitor_provenance_and_negation(self):
        self.turn("The latch did not slip.")
        self.turn("May I sit?")
        text, trace = self.turn("Back to the latch.")
        self.assertIn("Your account", text)
        self.assertIn("did not slip", text)
        self.assertFalse(trace["evidence"][0]["positive"])
        self.assertEqual(trace["evidence"][0]["source"], "visitor_report")

    def test_actual_same_result_for_other_subject_is_not_carried_over(self):
        self.turn("The brass latch slipped, but the silver spring held.")
        _, trial = self.turn("I tried the brass latch twice with the same result.")
        self.assertTrue(trial["repeated_result"])
        self.turn("May I sit?")
        _, trace = self.turn("Back to the silver spring.")
        self.assertIsNone(trace["trial_count"])
        self.assertIsNone(trace["repeated_result"])
        self.assertIsNone(trace["pending_evidence"])

    def test_actual_same_result_for_named_subject_survives(self):
        self.turn("The brass latch slipped, but the silver spring held.")
        _, trial = self.turn("I tried the brass latch twice with the same result.")
        self.assertTrue(trial["repeated_result"])
        self.turn("May I sit?")
        _, trace = self.turn("Back to the brass latch.")
        self.assertEqual(trace["trial_count"], "twice")
        self.assertTrue(trace["repeated_result"])

    def test_unmatched_pronoun_and_other_topics_expire_bookmark(self):
        for interrupt in ("Back to it.", "Back to the clock.", "May I sit?",
                          "I have a letter for you.", "Please do not ask about that.",
                          "He said, 'Back to the latch.'"):
            with self.subTest(interrupt=interrupt):
                self.setUp()
                self.turn("The latch slipped.")
                self.turn("May I sit?")
                _, first = self.turn(interrupt)
                _, second = self.turn("Back to the latch.")
                self.assertNotIn("resumed_subject", first)
                self.assertNotIn("resumed_subject", second)

    def test_invalid_input_does_not_spend_bookmark(self):
        self.turn("The latch slipped.")
        self.turn("May I sit?")
        with self.assertRaises(ValueError):
            self.visit.turn("")
        _, trace = self.turn("Back to the latch.")
        self.assertEqual(trace["resumed_subject"], "latch")

    def test_other_visit_cannot_resume(self):
        self.turn("The latch slipped.")
        self.turn("May I sit?")
        other = EvidenceReturnVisit(Individual(), "Eleanor")
        _, trace = other.turn("Back to the latch.")
        self.assertNotIn("resumed_subject", trace)

    def test_existing_mode_does_not_resume(self):
        base = OpinionBankVisit(Individual(), "control")
        for q in ("The latch slipped.", "May I sit?"):
            base.turn(q)
        _, trace = base.turn("Back to the latch.")
        self.assertNotIn("resumed_subject", trace)
