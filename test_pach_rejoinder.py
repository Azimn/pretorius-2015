import unittest

from pach import Individual
from pach_rejoinder import RejoinderVisit


class RejoinderTest(unittest.TestCase):
    def setUp(self):
        self.doctor = RejoinderVisit(Individual(), "agnes")

    def open(self):
        return self.doctor.turn("Could you help me carry this crate? A brass pin shifted on its own.")

    def test_practical_request_and_report_are_both_addressed(self):
        reply, trace = self.open()
        self.assertIn("take one end", reply)
        self.assertIn("Did you see it happen", reply)
        self.assertEqual(trace["evidence_state"], "reported")
        self.assertEqual(trace["calls"], 0)
        self.assertIsNone(trace["recorded"])

    def test_direct_repeat_and_next_action(self):
        self.open()
        reply, t = self.doctor.turn("I saw it move again.")
        self.assertEqual(t["evidence_state"], "reported_repeat")
        self.assertIn("compare", reply)
        self.assertIn("unchanged specimen", self.doctor.turn("What would you do next?")[0])

    def test_corrected_observation_is_not_reopened(self):
        self.open()
        self.assertEqual(self.doctor.turn("I was mistaken. It never moved.")[1]["evidence_state"], "withdrawn")
        self.assertIn("correct the record", self.doctor.turn("What would you do next?")[0])

    def test_quoted_denied_and_competing_requests_not_consumed(self):
        for text in (
            "My sister said, 'Would you help me carry the basket?' Am I obliged to call on her?",
            "I don't want you to help me move the crate.",
            "Would you help me lift this drawer? Did you meet my sister?",
        ):
            self.assertEqual(self.doctor.turn(text)[1]["route"], "repair")

    def test_tentative_and_hearsay_not_promoted(self):
        self.open()
        for text in ("Perhaps it never moved.", "The clerk said it never moved.", "I may have seen it move again."):
            self.assertEqual(self.doctor.turn(text)[1]["route"], "repair")
        self.assertNotIn("correct the record", self.doctor.turn("What would you do next?")[0])

    def test_closure_does_not_license_a_new_gambit(self):
        self.open()
        reply, t = self.doctor.turn("I would rather leave the pin alone now. Please leave that subject there.")
        self.assertEqual(reply, "Very well. We can leave it there.")
        self.assertIsNone(t["evidence_state"])
        self.assertEqual(self.doctor.turn("What would you do next?")[1]["route"], "repair")

    def test_expiry_and_separate_visitor(self):
        self.open()
        other = RejoinderVisit(self.doctor.individual, "miriam")
        self.assertEqual(other.turn("It's moving again.")[1]["route"], "repair")
        for word in ["Indeed.", "I see.", "Ah."]:
            self.doctor.turn(word)
        self.assertEqual(self.doctor.turn("I saw it move again.")[1]["route"], "repair")


if __name__ == "__main__":
    unittest.main()
