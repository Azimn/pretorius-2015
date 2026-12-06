import unittest
from pach import Individual
from pach_listening import ListeningVisit, LISTENING_MODE, social_move, contextual_challenge
from pach_scientist_voice import ScientistVoiceVisit, SCIENTIST_MODE

class ListeningTest(unittest.TestCase):
    def setUp(self):
        self.raw = "What else did he say?"
        self.calls = []
        def generate(messages):
            self.calls.append(messages)
            return self.raw, {}
        self.generator = generate
        self.visit = ListeningVisit(Individual(), "visitor", LISTENING_MODE, generate)

    def test_indirect_objection_keeps_active_opinion(self):
        self.visit.turn("Do you believe in conventional morality?")
        self.visit.turn("Why?")
        reply, trace = self.visit.turn("But conscience is not a scientific question.")
        self.assertEqual(trace["reason"], "contextual indirect objection")
        self.assertEqual(trace["calls"], 0)
        self.assertNotIn("?", reply)
        self.assertEqual(trace["retrieved"], ["disposition:conventional_morality"])

    def test_objection_does_not_capture_unrelated_or_compound_turn(self):
        self.visit.turn("Do you believe in conventional morality?")
        self.assertFalse(contextual_challenge("But the violin is out of tune.", self.visit._active_disposition))
        self.assertFalse(contextual_challenge("But morality matters. May I sit?", self.visit._active_disposition))
        self.visit.turn("I borrowed a compass.")
        self.assertFalse(contextual_challenge("But conscience matters.", self.visit._active_disposition))

    def test_repeated_indirect_objection_not_same_authored_line(self):
        self.visit.turn("Do you believe in conventional morality?")
        first, _ = self.visit.turn("But conscience is not a scientific question.")
        second, trace = self.visit.turn("But conscience is not a scientific question.")
        self.assertNotEqual(first, second)
        self.assertEqual(trace["calls"], 1)

    def test_loss_and_privacy(self):
        reply, trace = self.visit.turn("My father died recently. I would rather be alone.")
        self.assertEqual(trace["retrieved"], ["social:loss_privacy"])
        self.assertEqual(trace["calls"], 0)
        self.assertNotIn("?", reply)

    def test_no_false_loss_or_compound_capture(self):
        self.assertIsNone(social_move("I fear my father might die."))
        self.assertIsNone(social_move('He said "My father died."'))
        self.assertIsNone(social_move("My father died. What do you think of music?"))

    def test_release_without_active_topic(self):
        self.visit.turn("The weather is cold.")
        _, trace = self.visit.turn("Could we change the subject?")
        self.assertEqual(trace["retrieved"], ["social:release"])
        self.assertEqual(trace["calls"], 0)

    def test_offer_is_not_a_preference_question(self):
        reply, trace = self.visit.turn("May I offer you a glass of wine?")
        self.assertEqual(reply, "Yes, thank you.")
        self.assertEqual(trace["route"], "authored_social")
        self.assertIsNone(social_move("Do you like wine?"))

    def test_identity_break_rejected_before_history(self):
        self.raw = "I am not a scientist. I do not have a personal history."
        reply, trace = self.visit.turn("What is your view of the situation?")
        self.assertIn("explicit_self_identity_denial", trace["rejected"])
        self.assertNotIn("not a scientist", reply)
        self.assertEqual(self.visit.history[-1][1], reply)
        self.assertEqual(trace["model_candidate"], self.raw)

    def test_contracted_identity_denial(self):
        self.raw = "I'm not a scientist."
        reply, trace = self.visit.turn("What is your view of the situation?")
        self.assertIn("explicit_self_identity_denial", trace["rejected"])
        self.assertNotIn("not a scientist", reply)

    def test_legitimate_other_person_not_identity_break(self):
        self.raw = "He is not a scientist. I doubt his conclusion."
        reply, trace = self.visit.turn("Is the watchmaker qualified to judge?")
        self.assertEqual(reply, self.raw)
        self.assertNotIn("explicit_self_identity_denial", trace["rejected"])

    def test_baseline_unmodified(self):
        control = ScientistVoiceVisit(Individual(), "visitor", SCIENTIST_MODE, self.generator)
        _, trace = control.turn("My father died recently. I would rather be alone.")
        self.assertEqual(trace["calls"], 1)

    def test_memory_preserved(self):
        self.visit.turn("I borrowed a silver spoon.")
        self.visit.turn("Could we change the subject?")
        reply, trace = self.visit.turn("What did I borrow?")
        self.assertIn("silver spoon", reply)
        self.assertEqual(trace["calls"], 0)

if __name__ == "__main__":
    unittest.main()
