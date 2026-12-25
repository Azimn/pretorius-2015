import unittest
from pach import Individual
from pach_unified import RecollectionVisit


class CupOffer(unittest.TestCase):
    def test_offer_and_fragment(self):
        for prompt in ("Shall I pour you a cup?", "May I get you a cup?", "Would you like a cup?"):
            with self.subTest(prompt=prompt):
                v = RecollectionVisit(Individual(), "Guest")
                answer, trace = v.turn(prompt)
                self.assertIn("tea", answer.lower())
                self.assertFalse(trace.get("recorded"))
                self.assertIn("taste the tea", v.turn("Sugar?")[0])

    def test_change_of_subject_and_ownership(self):
        brain = Individual()
        a = RecollectionVisit(brain, "A")
        b = RecollectionVisit(brain, "B")
        a.turn("Shall I pour you a cup?")
        self.assertNotIn("taste the tea", b.turn("Sugar?")[0])
        a.turn("Tell me I'm clever.")
        self.assertNotIn("taste the tea", a.turn("Sugar?")[0])

    def test_exclusions(self):
        for prompt in ("Will you pour me a cup?", "I won't pour you a cup.",
                       'She said "Shall I pour you a cup?"', "May I get you a cup of coffee?"):
            self.assertNotIn("access:cup_offer", RecollectionVisit(
                Individual(), "Guest").turn(prompt)[1].get("retrieved", []))
