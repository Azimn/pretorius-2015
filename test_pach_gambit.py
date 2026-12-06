import unittest
from pach import Individual
from pach_gambit import GambitVisit, GAMBIT_MODE, GAMBITS
from pach_character import CharacterVisit, CHARACTER_MODE

class GambitTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def generate(messages):
            self.calls.append(messages)
            return "A curious matter.", {}
        self.visit = GambitVisit(Individual(), "visitor", GAMBIT_MODE, generate)

    def test_invitation_is_a_subject_not_an_answer(self):
        reply, trace = self.visit.turn("What would you like to discuss?")
        self.assertEqual(reply, GAMBITS["music"][0])
        self.assertEqual(trace["route"], "authored_gambit")
        self.assertEqual(trace["calls"], 0)
        self.assertFalse(self.calls)

    def test_change_does_not_return_to_active_topic(self):
        self.visit.turn("Do you like music?")
        reply, trace = self.visit.turn("Let's talk about something else.")
        self.assertEqual(trace["retrieved"], ["disposition:literature"])
        self.assertEqual(trace["route"], "authored_gambit")

    def test_refusal_is_respected(self):
        self.visit.turn("Choose a subject.")
        reply, trace = self.visit.turn("I'd rather not discuss that.")
        self.assertEqual(reply, "Very well. I won't insist.")
        self.assertIsNone(self.visit._active_disposition)
        reply, trace = self.visit.turn("You choose.")
        self.assertEqual(trace["retrieved"], ["disposition:literature"])

    def test_stop_is_not_subject_change(self):
        self.visit.turn("Choose a subject.")
        reply, trace = self.visit.turn("Drop the subject.")
        self.assertEqual(trace["reason"], "topic released")
        self.assertIsNone(self.visit._active_disposition)
        self.assertEqual(len(self.visit._gambits_used), 1)

    def test_exhaustion_does_not_repeat(self):
        replies = [self.visit.turn("Choose a subject.")[0] for _ in range(5)]
        self.assertEqual(len(set(replies)), 5)
        self.assertFalse(self.calls)

    def test_gambit_has_context(self):
        self.visit.turn("Choose a subject.")
        reply, trace = self.visit.turn("Why?")
        self.assertEqual(trace["retrieved"], ["disposition:music"])
        self.assertEqual(trace["calls"], 0)

    def test_compound_request_not_consumed(self):
        _, trace = self.visit.turn("Choose a subject. My brother is ill.")
        self.assertNotEqual(trace["route"], "authored_gambit")

    def test_memory_unchanged(self):
        self.visit.turn("I borrowed a silver spoon.")
        self.visit.turn("Choose a subject.")
        reply, trace = self.visit.turn("What did I borrow?")
        self.assertIn("silver spoon", reply)
        self.assertEqual(trace["route"], "procedural_memory")

    def test_baseline_unchanged(self):
        control = CharacterVisit(Individual(), "visitor", CHARACTER_MODE, lambda messages: ("A curious matter.", {}))
        reply, trace = control.turn("Choose a subject.")
        self.assertTrue(reply.startswith("Very much."))
        self.assertEqual(trace["route"], "authored_disposition")

if __name__ == "__main__":
    unittest.main()
