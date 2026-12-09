"""Development regression: a spoken callback must retain its subject."""
import unittest
from test_sustained_public_initiative import Visit

class CallbackContinuity(unittest.TestCase):
    def callback(self):
        v=Visit()
        v.turn("I enjoy the theatre.")
        v.turn("What do you mean?")
        v.turn("What is the time?")
        v.turn("I have a blue coat.")
        line, trace=v.turn("Is popularity evidence?")
        self.assertEqual(trace.get("initiative_kind"), "callback")
        self.assertIn("Applause", line)
        return v

    def test_rejoinder(self):
        for phrase in ("What would count as evidence?", "What would convince you?", "What would prove it?"):
            v=self.callback()
            line, trace=v.turn(phrase)
            self.assertEqual(trace.get("initiative_kind"), "followup")
            self.assertEqual(trace.get("calls"), 0)
            self.assertIn("repeated", line)

    def test_controls(self):
        for phrase in ('He asked, "What would convince you?"', "I am not asking what would convince you.", "My brother wonders what would convince you.", "What is the time?"):
            v=self.callback()
            self.assertNotEqual(v.turn(phrase)[1].get("initiative_kind"), "followup")
            self.assertNotEqual(v.turn("What would convince you?")[1].get("initiative_kind"), "followup")

    def test_release(self):
        v=self.callback()
        v.turn("I'd rather not discuss it.")
        self.assertIn("theatre", v._declined)
        self.assertNotEqual(v.turn("What would convince you?")[1].get("initiative_kind"), "followup")
