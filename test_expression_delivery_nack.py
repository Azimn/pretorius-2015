"""Deterministic host protocol regression; not dialogue quality evidence.
Run python -m unittest test_expression_delivery_nack test_expression_quarantine.
Execution pending at publication.
"""
import unittest
from expression_host_client import ExpressionClient


class DeliveryNackTests(unittest.TestCase):
    def test_negative_ack_clears_only_owner_context(self):
        requests = []
        rejected = set()

        def exchange(request):
            requests.append(request.copy())
            p = request["participant"]
            if request["op"] == "close":
                return dict(ok=True, closed=True, participant=p)
            return dict(ok=True, participant=p, version=1,
                        speech="response", receipt=str(len(requests)))

        client = ExpressionClient(exchange, lambda p, s: p not in rejected)
        client.turn("a", "play")
        client.turn("b", "book")
        a = client.receipts["a"]
        b = client.receipts["b"]
        rejected.add("a")
        with self.assertRaisesRegex(RuntimeError, "speech delivery rejected"):
            client.turn("a", "follow-up")
        self.assertEqual(requests[-2]["previous"], a)
        self.assertEqual(requests[-1], dict(op="close", participant="a"))
        self.assertNotIn("a", client.receipts)
        self.assertEqual(client.receipts["b"], b)
        client.turn("b", "follow-up")
        self.assertEqual(requests[-1]["previous"], b)
        rejected.clear()
        client.turn("a", "unrelated")
        self.assertNotIn("previous", requests[-1])
        self.assertIn("a", client.receipts)
