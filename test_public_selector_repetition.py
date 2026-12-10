"""Regression for public proposal repetition, not a live conversation rating."""
import unittest
from unittest.mock import patch
from pach_grounding import Hit
from pach_response_selection import choose_public

class PublicRepetitionTest(unittest.TestCase):
    def select(self, hits, recent, raw="What else?", alternative=None, allowed=True):
        with patch("pach_response_selection.safe", return_value=allowed), \
             patch("pach_response_selection.ground_public", return_value=hits), \
             patch("pach_response_selection.interpret_narration", return_value=None), \
             patch("pach_response_selection.donor_propose", return_value=alternative):
            return choose_public(raw, "", None, None, recent)

    def test_compound_repeat_is_rejected(self):
        old = Hit("old", "An experiment must be repeatable.")
        new = Hit("new", "An audience is not evidence.")
        hits, move, audit = self.select((old, new), [old.speech])
        self.assertIsNone(hits)
        self.assertIsNone(move)
        self.assertEqual(audit[0]["rejected"], "repeated")

    def test_fresh_followup_remains_eligible(self):
        new = Hit("new", "An audience is not evidence.")
        hits, _, audit = self.select((new,), ["An experiment must be repeatable."])
        self.assertEqual(hits, (new,))
        self.assertIsNone(audit[0]["rejected"])

    def test_rejection_does_not_veto_alternative(self):
        from types import SimpleNamespace
        old = Hit("old", "An experiment must be repeatable.")
        alternative = SimpleNamespace(speech="Let us examine the observations.", partial=False)
        hits, move, audit = self.select((old,), [old.speech], alternative=alternative)
        self.assertIsNone(hits)
        self.assertIs(move, alternative)

    def test_boundary_abstention_precedes_proposals(self):
        for raw in ('He said "What else?"', "Do not tell me your private affairs."):
            with self.subTest(raw=raw):
                self.assertEqual(self.select((Hit("x", "Private material"),), [], raw, allowed=False),
                                 (None, None, []))

    def test_question_does_not_exempt_repeated_statement(self):
        old = Hit("old", "An experiment must be repeatable.")
        question = Hit("q", "What did you observe?", act="question")
        hits, _, audit = self.select((old, question), [old.speech])
        self.assertIsNone(hits)
        self.assertEqual(audit[0]["rejected"], "repeated")

    def test_repeated_pure_question_is_consumed(self):
        question = Hit("q", "What did you observe?", act="question")
        hits, _, audit = self.select((question,), [question.speech])
        self.assertIsNone(hits)
        self.assertEqual(audit[0]["rejected"], "repeated")

    def test_repeated_question_yields_to_fresh_alternative(self):
        from types import SimpleNamespace
        question = Hit("q", "What did you observe?", act="question")
        alternative = SimpleNamespace(speech="The conditions matter as much as the result.", partial=False)
        hits, move, audit = self.select((question,), [question.speech],
                                        raw="The solution turned blue.", alternative=alternative)
        self.assertIsNone(hits)
        self.assertIs(move, alternative)
        self.assertEqual(audit[0]["rejected"], "repeated")

    def test_fresh_standalone_question_remains_eligible(self):
        question = Hit("q", "What did you observe?", act="question")
        hits, _, audit = self.select((question,), ["How did you prepare it?"])
        self.assertEqual(hits, (question,))
        self.assertIsNone(audit[0]["rejected"])

    def test_fresh_mixed_proposal_remains_eligible(self):
        hits = (Hit("new", "An audience is not evidence."),
                Hit("q", "What did you observe?", act="question"))
        selected, _, audit = self.select(hits, ["An experiment must be repeatable."])
        self.assertEqual(selected, hits)
        self.assertIsNone(audit[0]["rejected"])

    def test_previous_compound_consumes_its_question(self):
        question = Hit("q", "What did you observe?", act="question")
        hits, _, audit = self.select((question,), ["The conditions matter. What did you observe?"])
        self.assertIsNone(hits)
        self.assertEqual(audit[0]["rejected"], "repeated")

    def test_fresh_question_after_compound(self):
        question = Hit("q", "How did you prepare it?", act="question")
        hits, _, audit = self.select((question,), ["The conditions matter. What did you observe?"])
        self.assertEqual(hits, (question,))

    def test_new_session_does_not_consume_question(self):
        question = Hit("q", "What did you observe?", act="question")
        hits, _, _ = self.select((question,), [])
        self.assertEqual(hits, (question,))

if __name__ == "__main__":
    unittest.main()
