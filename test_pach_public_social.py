import unittest
from pach_habits import recognize

class PublicSocialTests(unittest.TestCase):
    def test_public(self):
        for text,key in [
            ("Are you much of a reader?", "public_reading"),
            ("I sell books for a living.", "public_bookseller"),
            ("I have come merely to make your acquaintance.", "public_acquaintance"),
            ("What are you working on today?", "public_work"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(recognize(text,None).key,key)

    def test_context(self):
        self.assertEqual(recognize("Mostly novels.","public_bookseller").key,"bookseller_novels")
        self.assertIsNone(recognize("Mostly novels.",None))

    def test_controls(self):
        for text in ['He sells books for a living.', 'I do not sell books for a living.', '"I sell books for a living."', 'Does he read much?']:
            with self.subTest(text=text):
                move=recognize(text,None)
                self.assertFalse(move and move.key.startswith("public_"))

if __name__ == "__main__":
    unittest.main()
