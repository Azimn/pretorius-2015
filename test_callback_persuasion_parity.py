"""Focused regression for equivalent persuasion wording on both spoken paths."""
import unittest
from pach_public_initiative import _THREAD

class PersuasionParity(unittest.TestCase):
    def test_both_spoken_paths(self):
        rows = [row for row in _THREAD if row[0] == "theatre" and
                "appreciative audience" in row[3]]
        self.assertEqual(len(rows), 2)
        import re
        for key, spoken, pattern, reply in rows:
            with self.subTest(spoken=spoken):
                for text in ("what would persuade you", "what would convince you",
                             "what would count as evidence"):
                    self.assertIsNotNone(re.fullmatch(pattern, text))
                for text in ("he asked what would persuade you",
                             "i am not asking what would persuade you",
                             "what would persuade you to leave"):
                    self.assertIsNone(re.fullmatch(pattern, text))
                self.assertIn("repeated", reply)

if __name__ == "__main__":
    unittest.main()
