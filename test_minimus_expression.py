import json
import unittest
from minimus_expression import Expression


class ExpressionTests(unittest.TestCase):
    def setUp(self):
        self.host = Expression()

    def ask(self, *args):
        return json.loads(json.dumps(self.host.turn(*args)))

    def test_interleaved(self):
        a = self.ask("A", "Could you recommend a play?")
        b = self.ask("B", "Could you recommend a novel?")
        for invalid in (None, b["receipt"], "wrong"):
            with self.assertRaises(ValueError):
                self.ask("A", "I haven't seen it.", invalid)
        self.assertEqual(self.ask("A", "I haven't seen it.", a["receipt"])["edge"],
                         ["play", "theatre_seen"])
        self.assertEqual(self.ask("B", "I've read them.", b["receipt"])["edge"],
                         ["book_recommend", "book_read"])
        with self.assertRaises(ValueError):
            self.ask("A", "I haven't seen it.", a["receipt"])

    def test_reset_and_referent(self):
        a = self.ask("A", "Could you recommend a play?")
        self.host.close("A")
        with self.assertRaises(ValueError):
            self.ask("A", "I haven't seen it.", a["receipt"])
        b = self.ask("A", "What do you do for pleasure?")
        result = self.ask("A", "I haven't seen it.", b["receipt"])
        self.assertEqual(result["speech"], "Which play are you referring to?")
        self.assertIsNone(result["edge"])

    def test_subject_independent(self):
        a = self.ask("A", "Do you enjoy painting?")
        result = self.ask("A", "What makes you think so?", a["receipt"])
        self.assertEqual(result["entry"], "art_pleasure")
        self.assertIn("sky", result["speech"])

    def test_input(self):
        for pid, text in [("", "Hello"), (" A", "Hello"), ("A", " "), ("A", "x"*1201)]:
            with self.assertRaises(ValueError):
                self.ask(pid, text)
