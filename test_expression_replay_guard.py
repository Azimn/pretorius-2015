import unittest
from expression_host_client import ExpressionClient


class ReplayGuard(unittest.TestCase):
    def test_invalid_reply_never_reaches_sink(self):
        for change in (dict(receipt="old"), dict(receipt="other"), dict(speech="  "), dict(version=True)):
            with self.subTest(change=change):
                heard = []
                def exchange(req):
                    if req["op"] == "close":
                        return dict(ok=True, closed=True, participant="A")
                    return dict(ok=True, participant="A", version=1,
                                speech="reply", receipt="new") | change
                client = ExpressionClient(exchange, lambda p, s: heard.append(s))
                client.receipts.update(A="old", B="other")
                with self.assertRaisesRegex(RuntimeError, "invalid turn response"):
                    client.turn("A", "Why?")
                self.assertEqual(heard, [])
                self.assertEqual(client.receipts, {"B": "other"})

    def test_distinct_receipts_preserve_context(self):
        heard = []
        requests = []
        def exchange(req):
            requests.append(req.copy())
            return dict(ok=True, participant=req["participant"], version=1,
                        speech="reply", receipt="fresh-" + str(len(requests)))
        client = ExpressionClient(exchange, lambda p, s: heard.append((p, s)))
        client.receipts.update(A="old", B="other")
        client.turn("A", "Why?")
        client.turn("B", "Tell me more.")
        client.turn("C", "Hello.")
        self.assertEqual(requests[0]["previous"], "old")
        self.assertEqual(requests[1]["previous"], "other")
        self.assertNotIn("previous", requests[2])
        self.assertEqual([p for p, s in heard], ["A", "B", "C"])
