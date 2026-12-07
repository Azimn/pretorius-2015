import unittest
from pach import Individual, Visit


class PilotTest(unittest.TestCase):
    def setUp(self):
        self.individual = Individual()
        self.calls = []
        self.raw = "Did you try it with the lamps out?"
        def generate(messages):
            self.calls.append(messages)
            return self.raw, {"eval_count": 12}
        self.generate = generate
        self.visit = Visit(self.individual, "agnes", "hybrid", self.generate)

    def test_whole_turn_hospitality_is_cheap(self):
        self.assertEqual(self.visit.turn("May I take a chair?")[1]["route"], "authored")
        self.assertEqual(self.calls, [])
        _, trace = self.visit.turn("May I take a chair? I have news of a death.")
        self.assertEqual(trace["calls"], 1)
        self.assertIn("authored_partial:hospitality.seat", trace["rejected"])

    def test_preference_is_not_offer(self):
        self.assertEqual(self.visit.turn("What do you drink?")[1]["route"], "authored")
        self.assertEqual(self.visit.turn("May I pour you a glass of sherry?")[1]["route"], "generated")

    def test_recent_exact_authored_repeat_can_be_rephrased(self):
        self.visit.turn("Good evening.")
        self.assertIn("authored_exact_repetition:hospitality.greet",
                      self.visit.turn("Good evening.")[1]["rejected"])

    def test_reports_across_visits_and_not_across_people(self):
        self.visit.turn("I borrowed a glass etching plate.")
        stranger = Visit(self.individual, "beatrice", "hybrid", self.generate)
        self.assertNotIn("etching", stranger.turn("What did I borrow?")[0])
        returned = Visit(self.individual, "agnes", "hybrid", self.generate)
        reply, trace = returned.turn("What did I borrow?")
        self.assertIn("a glass etching plate", reply)
        self.assertEqual(trace["retrieved"], ["report:1:1"])
        self.assertEqual(trace["calls"], 0)

    def test_correction_replaces_prior_report_not_tentative_claim(self):
        self.visit.turn("I borrowed a glass etching plate.")
        self.visit.turn("Perhaps I borrowed a prism.")
        self.visit.turn("I borrowed a prism or a glass tube.")
        self.visit.turn("I borrowed a prism. No, that isn't right.")
        self.assertIn("etching plate", self.visit.turn("What did I borrow?")[0])
        self.visit.turn("Actually, I borrowed a brass rule.")
        self.assertIn("brass rule", self.visit.turn("What did I borrow?")[0])

    def test_rejected_speech_and_fake_model_write_not_authoritative(self):
        self.raw = "I remember borrowing a trumpet with you."
        reply, trace = self.visit.turn("Did we meet at the theatre?")
        self.assertEqual(trace["route"], "repair")
        self.assertIn("possible_unverified_memory_or_action", trace["rejected"])
        self.assertFalse(self.individual.visitor_reports)
        self.raw = "What did you hear?"
        self.visit.turn("Someone rang the bell.")
        self.assertIn(reply, [m["content"] for m in self.calls[-1]])
        self.assertNotIn("trumpet", str(self.calls[-1]))

    def test_broken_backend_is_not_native_marker_or_blank(self):
        def no_model(_):
            raise TimeoutError()
        visit = Visit(self.individual, "agnes", "hybrid", no_model)
        reply, trace = visit.turn("What do you think the shadows mean?")
        self.assertTrue(reply)
        self.assertEqual(trace["route"], "repair")
        self.assertIn("model_error:TimeoutError", trace["rejected"])

    def test_control_model_is_not_persona_prompted(self):
        visit = Visit(self.individual, "agnes", "model", self.generate)
        visit.turn("Can you see it?")
        self.assertEqual(self.calls[0], [{"role": "user", "content": "Can you see it?"}])


if __name__ == "__main__":
    unittest.main()
