"""Process-level receipt regression, based on the documented Expression v1 contract.

Base: e37b9e5b9c263ce8eca5b1246822fab6157bf3d2
Execution pending: checkout unavailable (GitHub DNS resolution failed).
Run: python -m unittest test_expression_receipt_isolation -v
This is a scripted regression, not a conversational quality evaluation.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path


class ReceiptIsolationTests(unittest.TestCase):
    def test_rejected_turn_preserves_both_participant_sessions(self):
        root = Path(__file__).resolve().parent
        with subprocess.Popen(
            [sys.executable, str(root / "expression_stdio.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, cwd=root
        ) as proc:
            try:
                def send(**request):
                    proc.stdin.write(json.dumps(request) + "\n")
                    proc.stdin.flush()
                    return json.loads(proc.stdout.readline())

                a = send(op="turn", participant="a", text="Could you recommend a play?")
                b = send(op="turn", participant="b", text="Could you recommend a novel?")
                self.assertTrue(a["ok"] and b["ok"])
                self.assertNotEqual(a["receipt"], b["receipt"])
                for previous in (None, b["receipt"], "invalid"):
                    rejected = send(op="turn", participant="a",
                                    text="I haven't seen it.", previous=previous)
                    self.assertEqual(rejected, {"ok": False, "error": "invalid_request"})
                c = send(op="turn", participant="c", text="What do you do for pleasure?")
                unrelated = send(op="turn", participant="c",
                                 text="I haven't seen it.", previous=c["receipt"])
                self.assertTrue(unrelated["ok"])
                self.assertIsNone(unrelated["edge"])
                self.assertEqual(unrelated["blocked"], "theatre_seen")
                follow = send(op="turn", participant="a", text="I haven't seen it.",
                              previous=a["receipt"])
                self.assertTrue(follow["ok"])
                self.assertEqual(follow["edge"], ["play", "theatre_seen"])
                self.assertEqual(follow["calls"], 0)
                self.assertFalse(send(op="turn", participant="a",
                                      text="I haven't seen it.", previous=a["receipt"])["ok"])
                self.assertTrue(send(op="close", participant="a")["closed"])
                other = send(op="turn", participant="b", text="I've read them.",
                             previous=b["receipt"])
                self.assertTrue(other["ok"])
                self.assertEqual(other["edge"], ["book_recommend", "book_read"])
                self.assertEqual(other["calls"], 0)
            finally:
                proc.stdin.close()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            self.assertEqual(proc.returncode, 0)
