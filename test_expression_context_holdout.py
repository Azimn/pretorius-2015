"""Unfamiliar interleaving probe through the real Expression engine.

Run: python -m unittest -v test_expression_context_holdout
Pending runtime qualification; no expected speech is fabricated.
"""
import unittest
from minimus_expression import Expression


class ContextHoldout(unittest.TestCase):
    def test_interleaved_visits_and_rejected_foreign_receipt(self):
        engine = Expression()
        a = engine.turn("visitor-one", "Could you recommend a play?")
        b = engine.turn("visitor-two", "Could you recommend a novel?")
        self.assertEqual(a["calls"], 0)
        self.assertEqual(b["calls"], 0)
        with self.assertRaises(ValueError):
            engine.turn("visitor-one", "I haven't seen it.", b["receipt"])
        # An unrelated visitor cannot inherit the named work.
        c = engine.turn("visitor-three", "I haven't seen it.")
        self.assertEqual(c["route"], "repair")
        a2 = engine.turn("visitor-one", "I haven't seen it.", a["receipt"])
        b2 = engine.turn("visitor-two", "I've read them.", b["receipt"])
        self.assertEqual(a2["edge"], ("play", "theatre_seen") if isinstance(a2["edge"], tuple) else ["play", "theatre_seen"])
        self.assertEqual(b2["edge"], ("book_recommend", "book_read") if isinstance(b2["edge"], tuple) else ["book_recommend", "book_read"])
        engine.close("visitor-one")
        with self.assertRaises(ValueError):
            engine.turn("visitor-one", "Why?", a2["receipt"])
        for result in (a, b, c, a2, b2):
            print(result["participant"], result["route"], result["speech"])
