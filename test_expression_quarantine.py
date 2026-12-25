"""Host protocol regression using a deterministic transport double.
Run: python -m unittest test_expression_quarantine
Not a dialogue quality test; execution pending at publication.
"""
import unittest
from expression_host_client import ExpressionClient


class QuarantineTests(unittest.TestCase):
    def test_uncertain_close_blocks_only_affected_participant(self):
        requests = []
        delivered = []
        broken = True

        def exchange(request):
            requests.append(request.copy())
            p = request["participant"]
            if request["op"] == "close":
                if broken:
                    raise OSError("offline")
                return dict(ok=True, closed=True, participant=p)
            if p == "a" and request["text"] == "interrupt":
                raise OSError("lost response")
            return dict(ok=True, participant=p, version=1,
                        speech="response", receipt=str(len(requests)))

        client = ExpressionClient(exchange, lambda p, s: delivered.append(p))
        client.turn("a", "play")
        client.turn("b", "book")
        other = client.receipts["b"]
        with self.assertRaises(OSError):
            client.turn("a", "interrupt")
        with self.assertRaises(OSError):
            client.turn("a", "unrelated")
        self.assertEqual(requests[-1]["op"], "close")
        client.turn("b", "follow-up")
        self.assertEqual(requests[-1]["previous"], other)
        broken = False
        client.turn("a", "unrelated")
        self.assertEqual(requests[-2]["op"], "close")
        self.assertNotIn("previous", requests[-1])
        self.assertNotIn("a", client.uncertain)
        self.assertEqual(delivered, ["a", "b", "b", "a"])
