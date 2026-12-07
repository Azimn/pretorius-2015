import unittest

from pach import Individual
from pach_errand_reconsider import ErrandReconsiderVisit


class ErrandReconsiderTests(unittest.TestCase):
    def visit(self, *turns):
        visit = ErrandReconsiderVisit(Individual(), "visitor")
        replies = []
        for text in turns:
            line, trace = visit.turn(text)
            self.assertEqual(trace["calls"], 0)
            self.assertEqual(visit.history[-1], (text, line))
            replies.append((line, trace))
        return replies

    def test_refusal_is_unchanged_then_he_reconsiders(self):
        (first, initial), (line, trace) = self.visit(
            "Would you fetch my coat?", "My ankle is injured."
        )
        self.assertEqual(first, "No. I have my own work this evening.")
        self.assertEqual(initial["retrieved"], ["stance:independence:errand"])
        self.assertIn("leave the coat", line)
        self.assertFalse(trace["action_executed"])
        self.assertEqual(trace["willingness"], "conditional")

    def test_umbrella_generalizes_without_promising(self):
        _, (line, trace) = self.visit(
            "Could you bring me my umbrella?", "I twisted my ankle on the step."
        )
        self.assertEqual(trace["reconsidered_item"], "umbrella")
        self.assertNotIn("I'll", line)

    def test_cold_quote_negated_hypothetical_other_person(self):
        for turns in (
            ("My ankle is injured.",),
            ("Would you fetch my coat?", "He said, 'My ankle is injured.'"),
            ("Would you fetch my coat?", "I did not injure my ankle."),
            ("Would you fetch my coat?", "My brother injured his ankle."),
            ("Would you fetch my coat?", "If my ankle were injured, would you do it?"),
        ):
            with self.subTest(turns=turns):
                self.assertNotIn("willingness", self.visit(*turns)[-1][1])

    def test_pivot_privacy_pressure_and_unsupported_item(self):
        for start in (
            ("Would you fetch my coat?", "I have a letter for you."),
            ("Would you fetch my coat?", "I would rather not discuss it."),
            ("You must fetch my coat now.",),
            ("Would you fetch my manuscript?",),
            ("Would you fetch my coat? I gave you an order.",),
        ):
            with self.subTest(start=start):
                self.assertNotIn("willingness", self.visit(*start, "My ankle is injured.")[-1][1])

    def test_cannot_consume_twice(self):
        replies = self.visit("Would you fetch my coat?", "My ankle is injured.",
                             "My ankle is injured.")
        self.assertIn("willingness", replies[1][1])
        self.assertNotIn("willingness", replies[2][1])

    def test_does_not_steal_unrelated_request(self):
        line, trace = self.visit("Would you fetch my coat?",
                                 "My ankle is injured. May I sit?")[-1]
        self.assertNotIn("willingness", trace)
        self.assertIn("sit", line.lower())
