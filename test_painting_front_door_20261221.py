"""Development regression, not independent evaluation."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_front_door import authorize
from pach_public_thread import PUBLIC

class PaintingFrontDoor(unittest.TestCase):
    def test_preference(self):
        for raw in ("Do you enjoy painting?", "Would you take pleasure in painting?", "How do you feel about watercolour?"):
            with self.subTest(raw=raw):
                card, _ = authorize(raw)
                self.assertIsNotNone(card)
                self.assertEqual(card.key, "painting")
                self.assertEqual(card.speech, PUBLIC["painting"].opening[1])
    def test_controls(self):
        for raw in ('She said, "Do you enjoy painting?"', "Do you not enjoy painting?", "Does Henry enjoy painting?", "Do you enjoy painting? Where is Paris?"):
            self.assertIsNone(authorize(raw)[0], raw)
        self.assertIsNone(authorize("Do you enjoy painting?", blocked={"painting"})[0])
        self.assertIsNone(authorize("Do you enjoy painting?", recent={PUBLIC["painting"].opening[1]})[0])
    def test_switch(self):
        v = RecollectionVisit(Individual(), "Guest")
        for raw in ("Can we discuss repaired clocks?", "Do go on.", "I am not persuaded.", "Tell me more.", "Actually, let us leave clocks alone."):
            v.turn(raw)
        reply, trace = v.turn("Do you enjoy painting?")
        self.assertEqual(reply, PUBLIC["painting"].opening[1])
        self.assertEqual(v.history[-1], ("Do you enjoy painting?", reply))
        self.assertEqual(trace.get("calls"), 0)
        reply, trace = v.turn("Tell me more.")
        self.assertIn(reply, PUBLIC["painting"].detail)
        self.assertEqual(trace.get("calls"), 0)

if __name__ == "__main__":
    unittest.main()
