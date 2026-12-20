import unittest
from pach import Individual
from pach_front_door import authorize, shortlist
from pach_unified import RecollectionVisit

class FrontDoorTests(unittest.TestCase):
    def test_new_question_variants(self):
        cases = [
            ("Would you enjoy tending a garden?", "gardening"),
            ("Can you listen to Mendelssohn all evening?", "music"),
            ("Which would you choose, violets or roses?", "flowers"),
            ("Did you ever teach Henry Frankenstein?", "teacher_rival"),
            ("Who achieved normal size, Frankenstein or you?", "henry_technical_equal"),
            ("Would you object to a novelist getting the science wrong?", "science in a novel"),
            ("Would you prefer Dickens without the moral lessons?", "dickens"),
            ("What bothers you more, a dull tune or a repeated tune?", "music_box"),
            ("Do you enjoy apprentices who challenge you?", "pupils"),
            ("Have you ever been deceived by a pretty chart?", "wrong_curve"),
            ("Would you care for rainy weather?", "weather"),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                card, candidates = authorize(text)
                self.assertIsNotNone(card)
                self.assertEqual(card.key, expected)
                self.assertIn(expected,candidates)

    def test_same_subject_does_not_authorize_changed_claim(self):
        for text in [
            "Did Henry teach you?",
            "Did you never teach Henry Frankenstein?",
            "Did Clara teach Henry Frankenstein?",
            "Did you teach Henry Frankenstein after he was expelled?",
            "You stole Henry's work. Who achieved normal size, Henry or you?",
            "Did Henry smash your music box?",
            "Did you hate Mendelssohn after Clara played an awful concert?",
            "Did your garden in Leipzig earn a medal?",
            "Did you falsify a pretty chart?",
            "Would you prefer Dickens without the moral lessons because he stole your notes?",
            "Were violets from Henry or Clara?",
            "My friend asks: did you ever teach Henry Frankenstein?",
        ]:
            with self.subTest(text=text):
                self.assertIsNone(authorize(text)[0])
        self.assertTrue(shortlist("Did Henry teach you?"))
        self.assertIsNone(authorize("Did you ever teach Henry?", withheld={"teacher_rival"})[0])
        self.assertIsNone(authorize("Would you enjoy tending a garden?", blocked={"gardening"})[0])

    def test_actual_delivery_and_photo_resolution(self):
        v = RecollectionVisit(Individual(), "Visitor")
        for text in ("Can we talk about photographs and framing?", "Which part are you referring to?"):
            reply, trace = v.turn(text)
        self.assertEqual(reply, "Do you mean what the camera records, or what the frame leaves out?")
        raw = "The part outside the frame. Did you also invent a camera?"
        reply, trace = v.turn(raw)
        self.assertEqual(reply, "What is absent may be important to the occasion.")
        self.assertEqual(trace["covered"], [0])
        self.assertEqual(trace["unhandled"], [1])
        self.assertEqual(v.history[-1], (raw, reply))
        self.assertEqual(len(v.history), 3)
        self.assertEqual(trace["calls"], 0)

    def test_stale_clarification_not_reused(self):
        v=RecollectionVisit(Individual(),"Visitor")
        for text in ("Can we talk about photographs and framing?", "Which part are you referring to?", "Good night."):
            v.turn(text)
        reply,trace=v.turn("The part outside the frame.")
        self.assertNotEqual(trace.get("graph_act"),"photo_referent")

    def test_no_more_questions(self):
        v=RecollectionVisit(Individual(),"Visitor")
        for text in ("No more questions tonight, please.", "An inexplicable remark about an unfamiliar thing.", "Would you enjoy tending a garden?"):
            reply,trace=v.turn(text)
            self.assertNotIn("?",reply)
            self.assertEqual(v.history[-1],(text,reply))
        self.assertTrue(v.no_questions)
        v.turn("You can ask me questions again.")
        self.assertFalse(v.no_questions)

if __name__ == "__main__":
    unittest.main()
