import unittest

from pach import Individual
from pach_ordinary import OrdinaryVisit


class OrdinaryTest(unittest.TestCase):
    def setUp(self):
        self.visit = OrdinaryVisit(Individual(), "visitor")

    def ordinary(self, text):
        reply, trace = self.visit.turn(text)
        self.assertEqual(trace["calls"], 0)
        return reply, trace["route"]

    def test_compound_greeting_and_fatigue_not_an_interview(self):
        reply, route = self.ordinary("Good evening, Doctor. I feel very weary tonight.")
        self.assertEqual(route, "ordinary_opener")
        self.assertIn("Good evening", reply)
        self.assertIn("chair", reply)
        self.assertNotIn("?", reply)
        self.assertEqual(self.visit.history[-1][1], reply)

    def test_adjacency_required_and_used_rejoinder_not_repeated(self):
        self.assertNotIn("ordinary", self.ordinary("A little rest will do me good.")[1])
        self.ordinary("I had a tiring journey.")
        self.assertEqual(self.ordinary("A little rest will do me good.")[1], "ordinary_rejoinder")
        self.assertNotIn("ordinary", self.ordinary("A little rest will do me good.")[1])

    def test_quoted_negated_and_question_dont_steal_the_turn(self):
        cases = ("My uncle said, 'I feel weary.'", "I am not tired.",
                 "If I were tired I would go home.", "I am tired. Where is my coat?",
                 "I'm not tired, but I feel exhausted when I travel.",
                 "I am tired after walking, or perhaps I need something to eat.")
        for text in cases:
            with self.subTest(text=text):
                self.assertNotIn("ordinary", self.ordinary(text)[1])

    def test_obligation_and_relevant_continuation(self):
        speech, route = self.ordinary("My aunt asked me to tea, yet I feel obliged to go.")
        self.assertEqual(route, "ordinary_opener")
        self.assertIn("invitation", speech)
        self.assertIn("excuse", self.ordinary("I might write her a brief letter.")[0])

    def test_privacy_and_pivot_clear_packet(self):
        self.ordinary("A neighbour invited me to supper. I suppose I ought to go.")
        self.ordinary("I would rather be alone.")
        self.assertNotIn("ordinary", self.ordinary("I might write a note.")[1])
        self.ordinary("I feel weary today.")
        self.ordinary("Have you heard the bells?")
        self.assertNotIn("ordinary", self.ordinary("A little rest will do me good.")[1])

    def test_closure_respects_scope(self):
        self.ordinary("I am rather tired.")
        self.assertEqual(self.ordinary("Please drop the subject.")[0], "Very well. We can leave it there.")
        self.assertIsNone(self.visit.ordinary_topic)


if __name__ == "__main__":
    unittest.main()
