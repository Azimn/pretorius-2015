import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_quality import BY_KEY


class PlayReason(unittest.TestCase):
    def test_delivered_recommendation(self):
        for prompt in ("Could you recommend a play?", "Would you suggest a play?"):
            with self.subTest(prompt=prompt):
                v = RecollectionVisit(Individual(), "Guest")
                self.assertIn("Wilde", v.turn(prompt)[0])
                answer, trace = v.turn("Why is that?")
                self.assertEqual(answer, BY_KEY["playwright"].reason)
                self.assertEqual(trace["calls"], 0)
                example = v.turn("Could you tell me more?")[0]
                self.assertIn("blackmail", example)
                self.assertNotEqual(v.turn("Tell me more.")[0], example)

    def test_switch_and_separate_visitor(self):
        brain = Individual()
        a, b = (RecollectionVisit(brain, who) for who in ("A", "B"))
        a.turn("Could you recommend a play?")
        self.assertNotEqual(b.turn("Why is that?")[0], BY_KEY["playwright"].reason)
        a.turn("Could you recommend a novel?")
        self.assertEqual(a.turn("Why is that?")[0], BY_KEY["reading_now"].reason)
        self.assertNotIn("blackmail", a.turn("Tell me more.")[0])
