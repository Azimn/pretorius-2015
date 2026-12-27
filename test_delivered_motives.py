import unittest
from pach import Individual
from pach_unified import RecollectionVisit

ANSWER = "I like reading proofs on quiet days but I like setting type by hand on busy days."


class DeliveredMotives(unittest.TestCase):
    def test_default(self):
        for prompt, expected in [(ANSWER, "contextual_motives"),
                                 ("I like reading proofs and I like setting type by hand.", "mixed_motives"),
                                 ("I like reading proofs.", "question_return")]:
            with self.subTest(prompt=prompt):
                v = RecollectionVisit(Individual(), "A")
                v.turn("I am a printer.")
                reply, trace = v.turn(prompt)
                self.assertEqual(trace["route"], expected)
                self.assertFalse(trace["durable_preference"])
                self.assertEqual(v.history[-1], (prompt, reply))
                if prompt == ANSWER:
                    self.assertIn("proofs on quiet days", reply)
                    self.assertIn("type by hand on busy", reply)

    def test_scope(self):
        brain = Individual()
        v = RecollectionVisit(brain, "A")
        v.turn("I am a printer.")
        self.assertNotEqual(RecollectionVisit(brain, "B").turn(ANSWER)[1]["route"], "contextual_motives")
        v.turn("Do you like cats?")
        self.assertNotEqual(v.turn(ANSWER)[1]["route"], "contextual_motives")
        v = RecollectionVisit(brain, "C")
        v.turn("I am a bookbinder.")
        self.assertNotEqual(v.turn(ANSWER)[1]["route"], "contextual_motives")

    def test_immediate_recall(self):
        for key, expected in (("busy", "setting type"), ("quiet", "reading proofs")):
            v = RecollectionVisit(Individual(), "A")
            v.turn("I am a printer.")
            v.turn(ANSWER)
            q = f"Which do I prefer when it is {key}?"
            self.assertIn(expected, v.turn(q)[0])
            self.assertNotEqual(v.turn(q)[1]["route"], "qualified_recall")

    def test_contrasting_days(self):
        for first, second in (("busy", "quiet"), ("quiet", "busy")):
            v = RecollectionVisit(Individual(), "Guest")
            v.turn("I am a printer.")
            v.turn(ANSWER)
            v.turn(f"Which do I prefer when it is {first}?")
            line, trace = v.turn(f"And on {second} days?")
            self.assertEqual(trace["route"], "qualified_recall")
            self.assertIn("setting type" if second == "busy" else "reading proofs", line)
            self.assertIsNone(v._qualified)
