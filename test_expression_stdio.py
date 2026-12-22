import json
import subprocess
import sys
import unittest
from pathlib import Path


class ExpressionStdioTests(unittest.TestCase):
    def test_round_trip(self):
        root = Path(__file__).resolve().parent
        with subprocess.Popen(
            [sys.executable, str(root / "expression_stdio.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, cwd=root
        ) as proc:
            def exchange(request):
                proc.stdin.write(json.dumps(request) + "\n")
                proc.stdin.flush()
                return json.loads(proc.stdout.readline())

            a = exchange(dict(op="turn", participant="a",
                              text="Could you recommend a play?"))
            b = exchange(dict(op="turn", participant="b",
                              text="Could you recommend a novel?"))
            self.assertTrue(a["ok"] and b["ok"])
            self.assertFalse(exchange(dict(op="turn", participant="a",
                                           text="I haven't seen it.",
                                           previous=b["receipt"]))["ok"])
            self.assertFalse(exchange([])["ok"])
            result = exchange(dict(op="turn", participant="a",
                                   text="I haven't seen it.", previous=a["receipt"]))
            self.assertEqual(result["edge"], ["play", "theatre_seen"])
            result = exchange(dict(op="turn", participant="b",
                                   text="I've read them.", previous=b["receipt"]))
            self.assertEqual(result["edge"], ["book_recommend", "book_read"])
            self.assertTrue(exchange(dict(op="close", participant="a"))["closed"])
            self.assertFalse(exchange(dict(op="turn", participant="a",
                                           text="I haven't seen it.",
                                           previous=a["receipt"]))["ok"])
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=10), 0)
