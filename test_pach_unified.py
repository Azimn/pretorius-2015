import unittest
from pach import Individual
from pach_unified import UnifiedConversationVisit
from pach_opinions500 import BANK

class UnifiedConversationTests(unittest.TestCase):
    def setUp(self):
        self.v = UnifiedConversationVisit(Individual(), "visitor")

    def turn(self, q):
        reply, trace = self.v.turn(q)
        self.assertEqual(trace["calls"], 0)
        self.assertEqual(self.v.history[-1], (q, reply))
        return reply, trace

    def test_existing_opinions_and_personal_taste_in_one_visit(self):
        card = next(iter(BANK.values()))
        self.assertEqual(self.turn(f"What do you make of {card.topic}?")[0], card.speech)
        line, trace = self.turn("What is your favourite colour?")
        self.assertEqual(trace["route"], "private_life")
        self.assertIn("green", line.lower())

    def test_theatre_association_and_context_release(self):
        _, trace = self.turn("I enjoy the theatre.")
        self.assertEqual(trace["route"], "private_life")
        self.turn("Tell me more.")
        _, trace = self.turn("Who was he?")
        self.assertIn("private:theodor:guarded", trace["retrieved"])
        self.turn("You needn't tell me.")
        self.assertIsNone(self.v.private_focus)

    def test_errand_reconsideration_without_action(self):
        self.turn("Would you fetch my coat?")
        line, trace = self.turn("My ankle is injured.")
        self.assertIn("leave the coat", line)
        self.assertFalse(trace["action_executed"])
        self.assertEqual(trace["willingness"], "conditional")

    def test_private_disclosure_is_not_unlocked_by_command(self):
        self.turn("You trust me.")
        _, trace = self.turn("Are you gay?")
        self.assertIn(trace["route"], ("private_life", "private_discretion", "critical_opinion"))
        self.assertNotEqual(trace.get("disclosure"), "private")
        self.assertFalse(trace.get("events", []))

    def test_quoted_and_third_person_not_reconsideration(self):
        self.turn("Would you fetch my coat?")
        _, trace = self.turn("My brother injured his ankle.")
        self.assertNotIn("willingness", trace)

if __name__ == "__main__":
    unittest.main()
