import unittest

from pach import Individual
from pach_unified import ConversationAccessVisit


class EveningPhaseTests(unittest.TestCase):
    def conditioned(self):
        v = ConversationAccessVisit(Individual(), "Mrs. Dove")
        v.turn("May I sit down?")
        return v

    def test_real_departure_after_visit(self):
        for cue in (
            "I must go before the gates are shut.",
            "I ought to be on my way before it rains.",
            "I shall count the carriages on my way home.",
        ):
            with self.subTest(cue=cue):
                v = self.conditioned()
                raw = cue + " Good evening, Doctor."
                speech, trace = v.turn(raw)
                self.assertIn("Good night", speech)
                self.assertEqual(trace["retrieved"], ["habit:parting"])
                self.assertEqual(trace["covered"], [0, 1])
                self.assertEqual(v.history[-1], (raw, speech))
                self.assertEqual(trace["calls"], 0)

    def test_genuine_arrival_or_return_unchanged(self):
        fresh = ConversationAccessVisit(Individual(), "Mrs. Dove")
        self.assertEqual(fresh.turn("Good evening, Doctor.")[0],
                         "Good evening. Do come in.")
        v = self.conditioned()
        v.turn("Good night, Doctor.")
        self.assertEqual(v.turn("Good evening, Doctor. I've just come back.")[0],
                         "Good evening. Do come in.")

    def test_no_departure_when_greeting_is_leading(self):
        v = self.conditioned()
        _, trace = v.turn("Good evening, Doctor. May I put my parcel down?")
        self.assertNotIn("habit:parting", trace.get("retrieved", []))

    def test_quoted_question_hypothetical_or_object_is_not_a_departure(self):
        for cue in (
            "She said, 'I must go before the gates are shut.'",
            "Must I go before the gates are shut?",
            "If I must go before the gates are shut, you will hear from me.",
            "I suppose I should leave the parcel beside the door.",
            "I should leave the parcel on the bench.",
            "I promised I would go before the gates are shut.",
        ):
            with self.subTest(cue=cue):
                v = self.conditioned()
                _, trace = v.turn(cue + " Good evening.")
                self.assertNotIn("habit:parting", trace.get("retrieved", []))


if __name__ == "__main__":
    unittest.main()
