"""Reproduce a lost response after actual dispatch; full runtime pending."""
import unittest
from expression_host_client import ExpressionClient
from expression_stdio import dispatch
from minimus_expression import Expression


class InterruptionTests(unittest.TestCase):
    def test_lost_response_preserves_other_participant(self):
        host = Expression()
        delivered = []
        def exchange(request):
            result = dispatch(host, request)
            if request.get("text") == "I haven't seen it." and request["participant"] == "a":
                raise OSError("response lost after dispatch")
            return dict(ok=True, **result)
        client = ExpressionClient(exchange, lambda p, s: delivered.append((p, s)))
        client.turn("a", "Could you recommend a play?")
        client.turn("b", "Could you recommend a novel?")
        with self.assertRaisesRegex(OSError, "response lost"):
            client.turn("a", "I haven't seen it.")
        self.assertNotIn("a", client.receipts)
        self.assertEqual(len(delivered), 2)
        fresh = dispatch(host, dict(op="turn", participant="a",
                                    text="I haven't seen it."))
        self.assertIsNone(fresh["edge"])
        self.assertEqual(client.turn("b", "I've read them.")["edge"],
                         ["book_recommend", "book_read"])

    def test_failed_cleanup_preserves_original_error(self):
        def exchange(request):
            if request["op"] == "close":
                raise OSError("cleanup lost")
            raise OSError("turn lost")
        client = ExpressionClient(exchange, lambda p, s: None)
        client.receipts.update(a="old", b="other")
        with self.assertRaisesRegex(OSError, "turn lost"):
            client.turn("a", "Hello")
        self.assertEqual(client.receipts, {"b": "other"})
