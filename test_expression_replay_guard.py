import unittest
from expression_host_client import ExpressionClient


class ReplayGuard(unittest.TestCase):
    def test_invalid_reply_never_reaches_sink(self):
        for change in (dict(receipt="old"), dict(speech="  "), dict(version=True)):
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
