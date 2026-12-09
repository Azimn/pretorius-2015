"""Public topic release regression, authored development cases."""
import unittest
from test_sustained_public_initiative import Visit

class PublicTopicRelease(unittest.TestCase):
    def prepared(self):
        v = Visit()
        v.turn("I enjoy painting.")
        line, trace = v.turn("How so?")
        self.assertEqual(trace["route"], "initiative_rejoinder")
        self.assertIn("painter", line)
        return v

    def test_release_blocks_later_callback(self):
        for request in ("Could we change the subject?", "Let us talk about something else.", "Another subject, please."):
            with self.subTest(request=request):
                v = self.prepared()
                line, trace = v.turn(request)
                self.assertEqual(trace["route"], "initiative_release")
                self.assertIn("painting", v._declined)
                v.turn("What is the time?")
                v.turn("I have a blue coat.")
                self.assertEqual(v.turn("Can a measurement be misleading?")[1]["route"], "repair")

    def test_attribution_does_not_decline_topic(self):
        for statement in ('He said, "Could we change the subject?"', "My brother wants another subject.", "I do not want to change the subject."):
            v = self.prepared()
            v.turn(statement)
            self.assertNotIn("painting", v._declined)

if __name__ == "__main__":
    unittest.main()
