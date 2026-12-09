"""Regression for public painting callback: reuse the existing scientific bridge."""
import unittest
from test_sustained_public_initiative import Visit

class PaintingCallbackFollowthrough(unittest.TestCase):
    def prepare(self):
        v = Visit()
        for utterance in ("I enjoy painting.", "How so?", "What is the time?",
                          "I have a blue coat.", "Can a measurement be misleading?"):
            reply, trace = v.turn(utterance)
        self.assertEqual(trace.get("initiative_kind"), "callback")
        return v

    def test_followthrough(self):
        for phrase in ("How can you avoid that?", "How would you prevent that?",
                       "How do you guard against that?"):
            v = self.prepare()
            reply, trace = v.turn(phrase)
            self.assertEqual(trace.get("initiative_kind"), "followup")
            self.assertEqual(trace.get("calls"), 0)
            self.assertIn("observed", reply)

    def test_controls(self):
        for phrase in ('He asked, "How can you avoid that?"',
                       "I am not asking how you can avoid that.",
                       "My brother wonders how you can avoid that.",
                       "I'd rather not discuss it."):
            v = self.prepare()
            self.assertNotEqual(v.turn(phrase)[1].get("initiative_kind"), "followup")
            self.assertNotEqual(v.turn("How can you avoid that?")[1].get("initiative_kind"), "followup")
