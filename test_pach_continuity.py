import unittest
from pach import Individual
from pach_composed import ComposedVisit
from pach_continuity import ContinuityVisit, correction_context


class ContinuityTest(unittest.TestCase):
    def setUp(self):
        self.raw = "What happens when the window is shut?"
        self.messages = []
        def generator(messages):
            self.messages.append(messages)
            return self.raw, {}
        self.generator = generator
        self.individual = Individual()
        self.visit = ContinuityVisit(self.individual, "visitor", "hybrid-continuity", generator)
        self.visit.turn("The flame bends only when the window is open.")
        self.raw = "Does it stop entirely?"

    def test_direct_correction_rejects_another_question(self):
        text = "I told you it ceases when the window shuts. What difference does that make?"
        reply, trace = self.visit.turn(text)
        self.assertEqual(trace["route"], "correction_repair")
        self.assertNotIn("?", reply)
        self.assertEqual(trace["correction"]["visitor_report"], "it ceases when the window shuts")
        self.assertEqual(self.visit.history[-1], (text, reply))
        self.assertIn("Do not end with another question", self.messages[-1][0]["content"])

    def test_direct_response_retained(self):
        self.raw = "Then the open window is a condition of the effect, not yet its explanation."
        reply, trace = self.visit.turn("I told you it ceases when the window shuts. What difference does that make?")
        self.assertEqual(reply, self.raw)
        self.assertEqual(trace["route"], "generated")

    def test_unmarked_question_preserved(self):
        reply, trace = self.visit.turn("What difference does that make?")
        self.assertEqual(reply, self.raw)
        self.assertNotIn("correction", trace)

    def test_first_turn_or_quotation_not_a_correction(self):
        self.assertIsNone(correction_context("I told you it stopped. Why?", []))
        self.assertIsNone(correction_context('He said "I told you so." Why?', self.visit.history))

    def test_no_report_write(self):
        self.visit.turn("I told you I borrowed a compass. What difference does that make?")
        self.assertFalse(self.individual.visitor_reports)

    def test_old_composed_mode_stays_control(self):
        control = ComposedVisit(Individual(), "visitor", "hybrid-composed", self.generator)
        self.raw = "What happens when the window is shut?"
        control.turn("The flame bends only when the window is open.")
        self.raw = "Does it stop entirely?"
        reply, trace = control.turn("I told you it ceases when the window shuts. What difference does that make?")
        self.assertEqual(reply, self.raw)
        self.assertNotIn("correction", trace)

    def test_correction_without_explanation_can_clarify(self):
        reply, trace = self.visit.turn("That is not what I meant.")
        self.assertEqual(reply, self.raw)
        self.assertFalse(trace["correction"]["direct_request"])

    def test_exact_repetition_guard_remains_active(self):
        self.raw = self.visit.history[-1][1]
        reply, trace = self.visit.turn("What difference does that make?")
        self.assertNotEqual(reply, self.raw)
        self.assertIn("exact_recent_repetition", trace["rejected"])

    def test_failed_backend_does_not_repeat_a_question(self):
        def timeout(messages):
            raise TimeoutError()
        visit = ContinuityVisit(Individual(), "visitor", "hybrid-continuity", timeout)
        visit.turn("The door is shut.")
        reply, trace = visit.turn("I already answered that. Why?")
        self.assertEqual(trace["route"], "correction_repair")
        self.assertNotIn("?", reply)
        self.assertIn("model_error:TimeoutError", trace["rejected"])


if __name__ == "__main__":
    unittest.main()
