"""Actual process regression for ambiguous request ownership."""
import json
import subprocess
import sys
import unittest
from pathlib import Path


class DuplicateFieldTests(unittest.TestCase):
    def test_ambiguous_requests_preserve_context(self):
        root = Path(__file__).resolve().parent
        with subprocess.Popen(
            [sys.executable, str(root / "expression_stdio.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, cwd=root
        ) as proc:
            def raw(line):
                proc.stdin.write(line + "\n")
                proc.stdin.flush()
                return json.loads(proc.stdout.readline())

            def turn(p, text, **extra):
                return raw(json.dumps(dict(op="turn", participant=p,
                                           text=text, **extra)))

            try:
                a = turn("a", "Could you recommend a play?")
                b = turn("b", "Could you recommend a novel?")
                self.assertTrue(a["ok"] and b["ok"])
                self.assertFalse(raw('{"op":"close","participant":"a","participant":"b"}')["ok"])
                self.assertFalse(raw('{"op":"turn","participant":"a","text":"I have not seen it.","previous":'
                                     + json.dumps(b["receipt"]) + ',"previous":'
                                     + json.dumps(a["receipt"]) + '}')["ok"])
                self.assertEqual(turn("a", "I haven't seen it.", previous=a["receipt"])["edge"],
                                 ["play", "theatre_seen"])
                self.assertEqual(turn("b", "I've read them.", previous=b["receipt"])["edge"],
                                 ["book_recommend", "book_read"])
                c = turn("c", "What do you do for pleasure?")
                self.assertEqual(turn("c", "I haven't seen it.", previous=c["receipt"])["route"],
                                 "repair")
            finally:
                proc.stdin.close()
                proc.wait(timeout=10)
                proc.stdout.close()
