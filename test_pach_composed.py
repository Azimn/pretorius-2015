import unittest
from pach import Individual, Visit
from pach_composed import ComposedVisit, split_opening


class CompositionTest(unittest.TestCase):
    def setUp(self):
        self.individual = Individual()
        self.messages = []
        self.raw = "What did the man say?"
        def model(messages):
            self.messages.append(messages)
            return self.raw, {}
        self.model = model
        self.visit = ComposedVisit(self.individual, "agnes", "hybrid-composed", model)

    def test_permission_and_disclosure(self):
        reply, trace = self.visit.turn("May I sit? I've had a dreadful morning.")
        self.assertEqual(reply, "Certainly. Sit down. What did the man say?")
        self.assertEqual(trace["calls"], 1)
        self.assertEqual(trace["route"], "composed")
        self.assertEqual(self.messages[-1][-1]["content"], "I've had a dreadful morning.")
        self.assertIn("already answered", self.messages[-1][0]["content"])
        self.assertEqual(len(self.visit.history), 1)
        self.assertEqual(self.visit.history[0][0], "May I sit? I've had a dreadful morning.")

    def test_two_cheap_acts(self):
        self.visit.turn("I borrowed a brass rule.")
        reply, trace = self.visit.turn("Good evening. What did I borrow?")
        self.assertIn("a brass rule", reply)
        self.assertEqual(trace["calls"], 0)
        self.assertEqual(trace["components"][1]["route"], "procedural_memory")

    def test_no_partial_memory_write(self):
        self.visit.turn("Good evening. I borrowed a brass rule.")
        self.assertFalse(self.individual.visitor_reports)

    def test_old_control_unchanged(self):
        control = Visit(Individual(), "agnes", "hybrid", self.model)
        _, trace = control.turn("May I sit? I've had a dreadful morning.")
        self.assertEqual(trace["route"], "generated")
        self.assertEqual(self.messages[-1][-1]["content"], "May I sit? I've had a dreadful morning.")

    def test_negation_and_quotation_not_split(self):
        for text in ("May I sit? Actually, I'd rather stand.",
                     'Good evening. I said "May I sit?"',
                     "May I sit? I would rather not.",
                     "Good evening. I came. I saw him."):
            with self.subTest(text=text):
                self.assertIsNone(split_opening(text))

    def test_offline_partial_explicit(self):
        visit = ComposedVisit(Individual(), "agnes", "hybrid-composed-offline")
        reply, trace = visit.turn("May I sit? My brother is ill.")
        self.assertEqual(reply, "Certainly. Sit down. Go on.")
        self.assertEqual(trace["calls"], 0)
        self.assertEqual(trace["components"][1]["route"], "repair")

    def test_assistant_contraction_rejected(self):
        self.raw = "I'm here to help."
        reply, trace = self.visit.turn("May I sit? My brother is ill.")
        self.assertEqual(reply, "Certainly. Sit down. Go on.")
        self.assertIn("composition_overlap_or_assistant_register", trace["rejected"])

    def test_model_failure_preserves_opening(self):
        def timeout(messages):
            raise TimeoutError()
        visit = ComposedVisit(Individual(), "agnes", "hybrid-composed", timeout)
        reply, trace = visit.turn("May I sit? My brother is ill.")
        self.assertEqual(reply, "Certainly. Sit down. Go on.")
        self.assertIn("model_error:TimeoutError", trace["rejected"])

    def test_no_cross_visitor_recall(self):
        self.visit.turn("I borrowed a brass rule.")
        stranger = ComposedVisit(self.individual, "other", "hybrid-composed", self.model)
        reply, trace = stranger.turn("Good evening. What did I borrow?")
        self.assertNotIn("brass", reply)
        self.assertEqual(trace["calls"], 0)


if __name__ == "__main__":
    unittest.main()
