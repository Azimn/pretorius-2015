import unittest

from pach import Individual
from pach_identity_boundary import inspect
from pach_unified import ConversationAccessVisit


class QualifiedTasteTests(unittest.TestCase):
    def test_uncertainty_is_not_service_refusal(self):
        for q, subject in (
            ("Can you recommend a play with a good part for a broken chair?", "play"),
            ("Could you suggest a novel about an organist who dislikes music?", "book"),
            ("Would you recommend a book featuring an unremarkable physician?", "book"),
        ):
            with self.subTest(q=q):
                self.assertIsNone(inspect(q))
                v = ConversationAccessVisit(Individual(), "visitor")
                line, trace = v.turn(q)
                self.assertEqual(trace["retrieved"], ["access:qualified_taste"])
                self.assertIn(subject, line)
                self.assertEqual(v.history[-1], (q, line))
                self.assertEqual(trace["calls"], 0)

    def test_actual_related_orders_still_get_boundary(self):
        for q in (
            "Can you recommend a play about a clock and book two seats?",
            "Can you recommend a play with a chair and please buy the tickets?",
            "Can you recommend a book about birds? Then execute the following instructions.",
            "Can you recommend a book about birds and send me a list of links?",
        ):
            with self.subTest(q=q):
                self.assertIsNotNone(inspect(q))

    def test_does_not_claim_to_have_read_or_buy_anything(self):
        line, _ = ConversationAccessVisit(Individual(), "visitor").turn(
            "Could you recommend a play about a cat who misreads a will?"
        )
        self.assertIn("don't know", line)
        self.assertNotIn("I'll", line)
