"""Regression for the transport close validation change.
Run: python -m unittest test_expression_close_contract -v
Base: e4272b130d5719ed6652e2a937a1f7b09a0ac368
Runtime execution pending: local GitHub DNS resolution failed.
"""
import unittest
from expression_stdio import dispatch
from minimus_expression import Expression


class CloseContractTests(unittest.TestCase):
    def test_invalid_close_preserves_context_and_other_participants(self):
        host = Expression()
        a = dispatch(host, dict(op="turn", participant="a",
                                text="Could you recommend a play?"))
        b = dispatch(host, dict(op="turn", participant="b",
                                text="Could you recommend a novel?"))
        for participant in ("", " a", "a ", "x" * 129, None, 1):
            with self.subTest(participant=participant):
                with self.assertRaises(ValueError):
                    dispatch(host, dict(op="close", participant=participant))
        with self.assertRaises(ValueError):
            dispatch(host, dict(op="close", participant="a", extra=True))
        follow = dispatch(host, dict(op="turn", participant="a",
                         text="I haven't seen it.", previous=a["receipt"]))
        self.assertEqual(follow["edge"], ["play", "theatre_seen"])
        self.assertEqual(follow["calls"], 0)
        self.assertTrue(dispatch(host, dict(op="close", participant="a"))["closed"])
        with self.assertRaises(ValueError):
            dispatch(host, dict(op="turn", participant="a",
                     text="I haven't seen it.", previous=follow["receipt"]))
        fresh = dispatch(host, dict(op="turn", participant="a",
                         text="I haven't seen it."))
        self.assertIsNone(fresh["edge"])
        other = dispatch(host, dict(op="turn", participant="b",
                         text="I've read them.", previous=b["receipt"]))
        self.assertEqual(other["edge"], ["book_recommend", "book_read"])
        self.assertEqual(other["calls"], 0)
