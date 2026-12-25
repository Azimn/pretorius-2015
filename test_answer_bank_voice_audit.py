"""Editorial contract tests; these are not independent performance ratings."""
import unittest

from evaluation.answer_bank_voice_audit import audit
from pach import Individual
from pach_unified import RecollectionVisit


class AnswerBankVoiceTests(unittest.TestCase):
    def test_corpus_screen_and_live_sources(self):
        report, rows = audit()
        self.assertEqual(report["scopes"]["archive"], 2467)
        self.assertGreater(report["scopes"]["active_json"], 2000)
        self.assertGreaterEqual(report["scopes"]["active_opinion"], 500)
        self.assertGreater(report["scopes"]["python_literal_candidate"], 1000)
        self.assertTrue(all(len(row["sha256"]) == 64 for row in rows))
        self.assertEqual(sum(report["scopes"].values()), len(rows))

    def test_repair_accepts_responsibility(self):
        visit = RecollectionVisit(Individual(), "Guest")
        visit.turn("Hello.")
        answer, trace = visit.turn("You have misunderstood me.")
        self.assertEqual(answer, "Ah, then the fault is mine. What did you intend?")
        self.assertEqual(trace["route"], "social_repertoire")
        self.assertEqual(trace["calls"], 0)
        answer, trace = visit.turn("That was unkind.")
        self.assertEqual(answer, "Yes, I fear it was. Forgive me.")
        self.assertEqual(trace["calls"], 0)

    def test_trust_and_followthrough(self):
        visit = RecollectionVisit(Individual(), "Guest")
        answer, trace = visit.turn("Do you trust me?")
        self.assertIn("experience", answer)
        self.assertEqual(trace["route"], "social_repertoire")
        answer, trace = visit.turn("How do I earn your trust?")
        self.assertIn("Time", answer)
        self.assertEqual(trace["retrieved"], ["social:trust:follow"])
        self.assertEqual(trace["calls"], 0)

    def test_life_worth_reason(self):
        visit = RecollectionVisit(Individual(), "Guest")
        visit.turn("What makes life worth living?")
        answer, trace = visit.turn("Why?")
        self.assertIn("learn", answer)
        self.assertIn("solitude", answer)
        self.assertEqual(trace["retrieved"], ["social:life_worth:follow"])
        self.assertEqual(trace["calls"], 0)

    def test_public_access_points(self):
        cases = {
            "Can we talk about photographs?": "beyond the lens",
            "Can we talk about silence among friends?": "without giving offence",
            "Can we talk about annotations in books?": "quarrel",
            "Can we talk about dreams?": "explanation too quickly",
            "Can we talk about the clock?": "telling the time",
        }
        for prompt, phrase in cases.items():
            with self.subTest(prompt=prompt):
                visit = RecollectionVisit(Individual(), "Guest")
                answer, trace = visit.turn(prompt)
                self.assertIn(phrase, answer)
                self.assertEqual(trace["route"], "conversation_graph")
                self.assertEqual(trace["calls"], 0)


if __name__ == "__main__":
    unittest.main()
