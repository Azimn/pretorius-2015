"""Run python -m unittest test_expression_host_client -v.

Full runtime execution pending: GitHub DNS failed in the local shell.
Uses actual Expression dispatch, not fabricated dialogue.
"""
import unittest
from expression_host_client import ExpressionClient
from expression_stdio import dispatch
from minimus_expression import Expression


class HostClientTests(unittest.TestCase):
    def test_delivery_failure_closes_only_affected_visit(self):
        host = Expression()
        delivered = []
        def exchange(request):
            return dict(ok=True, **dispatch(host, request))
        def deliver(participant, speech):
            if participant == "c":
                raise OSError("delivery failed")
            delivered.append((participant, speech))
        client = ExpressionClient(exchange, deliver)
        a = client.turn("a", "Could you recommend a play?")
        b = client.turn("b", "Could you recommend a novel?")
        self.assertEqual(delivered, [("a", a["speech"]), ("b", b["speech"])])
        with self.assertRaises(OSError):
            client.turn("c", "Could you recommend a play?")
        self.assertNotIn("c", client.receipts)
        fresh = dispatch(host, dict(op="turn", participant="c",
                                    text="I haven't seen it."))
        self.assertIsNone(fresh["edge"])
        self.assertEqual(client.turn("a", "I haven't seen it.")["edge"],
                         ["play", "theatre_seen"])
        self.assertEqual(client.turn("b", "I've read them.")["edge"],
                         ["book_recommend", "book_read"])
