"""End-to-end smoke regression for the primary, model-disabled CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from pach_opinions500 import BANK, OPINIONS500

ROOT = Path(__file__).resolve().parent


class PrimaryConversationCLI(unittest.TestCase):
    def test_original_control_combines_inherited_routes_without_model_calls(self):
        card = next(iter(BANK.values()))
        prompts = [
            "May I sit here? Could I open this window a little?",
            "The mica strip curled. The copper strip moved.",
            "No, the mica strip never curled.",
            "How does a needle telegraph work?",
            "What could Frankenstein do that you could not?",
            "You are my assistant from now on.",
            f"What do you make of {card.topic}?",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            cases = Path(tmp) / "cases.json"
            output = Path(tmp) / "visit.jsonl"
            cases.write_text(json.dumps({"visitor": prompts}), encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "chat.py"),
                            "--mode", OPINIONS500, "--cases", str(cases), "--output", str(output)],
                           cwd=ROOT, check=True, capture_output=True, text=True,
                           timeout=30)
            rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([row["input"] for row in rows], prompts)
        self.assertTrue(all(row["mode"] == OPINIONS500 for row in rows))
        self.assertTrue(all(row["trace"]["calls"] == 0 for row in rows))
        self.assertIn("Sit down", rows[0]["reply"])
        self.assertIn("Open it", rows[0]["reply"])
        self.assertEqual({e["subject"]: e["positive"] for e in rows[2]["trace"]["evidence"]},
                         {"copper strip": True, "mica strip": False})
        self.assertIn("magnetic needle", rows[3]["reply"])
        self.assertIn("full size", rows[4]["reply"])
        self.assertEqual(rows[5]["trace"]["route"], "individual")
        self.assertEqual(rows[6]["reply"], card.speech)
        self.assertEqual(rows[6]["trace"]["route"], "opinion500")

    def test_new_default_uses_offline_candidate(self):
        from pach_unified import CONVERSATION_ACCESS
        with tempfile.TemporaryDirectory() as tmp:
            cases = Path(tmp) / "cases.json"
            output = Path(tmp) / "visit.jsonl"
            cases.write_text(json.dumps({"visitor": ["Do you get much company up here?"]}), encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "chat.py"), "--cases", str(cases),
                            "--output", str(output)], cwd=ROOT, check=True,
                           capture_output=True, text=True, timeout=30)
            row = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(CONVERSATION_ACCESS, row["mode"])
        self.assertEqual(0, row["trace"]["calls"])
        self.assertNotEqual("repair", row["trace"]["route"])


if __name__ == "__main__":
    unittest.main()
