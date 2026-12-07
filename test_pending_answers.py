import unittest
from unittest.mock import patch

from native_bridge import NativeDialogue
from pending_answers import PendingAnswers


class PendingAnswerTests(unittest.TestCase):
    def test_only_the_prompt_that_was_spoken_licenses_a_location(self):
        f = PendingAnswers()
        self.assertIsNone(f.answer("It was inside the drawer."))
        f.observe("Oh, how unfortunate. Where did you last have it?")
        reply, trace = f.answer("It was inside my drawer. I checked the hall already.")
        self.assertIn("Inside your drawer", reply)
        self.assertEqual(trace["question"], "location")
        self.assertEqual(f.answer("No, on the shelf.")[1]["kind"], "pending_correction")
        self.assertIsNone(f.answer("Actually, under the stairs."))

    def test_uncertainty_not_promoted_to_fact(self):
        f = PendingAnswers()
        f.observe("Where did you last have it?")
        reply, trace = f.answer("It might be on the shelf, but I did not see it there.")
        self.assertNotIn("shelf", reply)
        self.assertEqual(trace["kind"], "pending_uncertain")

    def test_sighting_and_expiration(self):
        f = PendingAnswers()
        f.observe("What did you see? Something good, I hope.")
        self.assertIn("A woman in a blue veil", f.answer("I saw a woman in a blue veil.")[0])
        self.assertIsNone(f.answer("I saw a second woman."))
        f.observe("What did you see?")
        self.assertIsNone(f.answer("Would you pass me the glass?"))
        self.assertIsNone(f.answer("I saw a black thread."))

    def test_never_overrides_new_question_or_echoes_reported_speech(self):
        f = PendingAnswers()
        f.observe("Where did you last have it?")
        self.assertIsNone(f.answer("It was under the stair. Would you have a look?"))
        f.observe("Where did you last have it?")
        self.assertIsNone(f.answer("It was under the stair, he said."))

    def test_marker_variants_never_reach_hybrid_output(self):
        for output in ("P2015 NO MATCH", "P2015_NO_MATCH", "Answer: P2015 NO MATCH"):
            with self.subTest(output=output), patch("native_bridge.volley", side_effect=["Hello.", output]):
                bridge = NativeDialogue()
                self.assertIsNone(bridge.choose("fallback","May I call?","Python fallback","Harriet",None))
                self.assertFalse(bridge.sessions)


if __name__ == "__main__":
    unittest.main()
