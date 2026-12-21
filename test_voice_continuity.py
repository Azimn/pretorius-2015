import unittest
from pach import Individual
from pach_unified import RecollectionVisit


class VoiceContinuity(unittest.TestCase):
    def setUp(self):
        self.visit = RecollectionVisit(Individual(), "Guest")

    def say(self, raw):
        reply, trace = self.visit.turn(raw)
        self.assertEqual(self.visit.history[-1], (raw, reply))
        self.assertEqual(trace['calls'], 0)
        return reply

    def test_preference_and_example(self):
        self.assertIn("Yes.", self.say("Do you like to paint?"))
        self.assertIn("sky", self.say("Why?"))
        self.assertIn("garden wall", self.say("Tell me more."))
        self.assertIn("artist", self.say("What about the rest?"))
        self.assertIn("brick", self.say("Did you agree with him?"))

    def test_drawing_and_shared_interest(self):
        self.assertIn("pencil", self.say("Are you fond of drawing?"))
        self.assertIn("thumb", self.say("What do you enjoy about it?"))
        self.assertIn("improve", self.say("I draw too."))
        self.assertIn("Watercolour", self.say("I work in oils."))

    def test_ability_does_not_imply_preference(self):
        self.assertIn("I can draw", self.say("Can you draw?"))
        self.assertNotIn("sky", self.say("Why?"))

    def test_no_invented_referent(self):
        self.say("Do you enjoy painting?")
        self.assertNotIn("brick", self.say("Was he right?"))
        self.say("Can you draw?")
        self.say("Tell me more.")
        self.say("Never mind.")
        self.assertNotIn("artist", self.say("What went wrong?"))

    def test_quiet_preserves_answer(self):
        self.say("No more questions tonight.")
        answer = self.say("What is life?")
        self.assertIn("living thing", answer)
        self.assertNotIn("?", answer)
        self.assertTrue(self.visit.no_questions)
        self.assertNotIn("?", self.say("I prefer oils."))
        self.say("You may ask questions again.")
        self.assertFalse(self.visit.no_questions)

    def test_quoted_and_compound(self):
        for raw in ('He asked, "Why?"', "Why? Do you trust me?", "If you liked it, why?"):
            self.visit = RecollectionVisit(Individual(), "Guest")
            self.say("Do you enjoy painting?")
            self.assertNotIn("sky", self.say(raw))
