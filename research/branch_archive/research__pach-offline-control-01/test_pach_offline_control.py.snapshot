import tempfile
import unittest
from pathlib import Path
from pach import Individual
from evaluation.pach_offline_control import ListeningDisabled, run

class OfflineControlTest(unittest.TestCase):
    def test_authored_voice_and_recall_survive(self):
        subject = ListeningDisabled(Individual(), "visitor")
        reply, trace = subject.turn("Are you a villain?")
        self.assertIn("scientist", reply)
        self.assertEqual(trace["calls"], 0)
        subject.turn("I borrowed a copper sieve.")
        reply, trace = subject.turn("What did I borrow?")
        self.assertIn("copper sieve", reply)
        self.assertEqual(trace["calls"], 0)

    def test_unmatched_turn_is_explicit_ablation(self):
        subject = ListeningDisabled(Individual(), "visitor")
        _, trace = subject.turn("The curtain has fallen off the window.")
        self.assertEqual(trace["calls"], 0)
        self.assertTrue(trace["model_disabled"])
        self.assertIn("model_disabled_ablation", trace["rejected"])
        self.assertEqual(trace["route"], "repair")

    def test_full_cohort_both_modes(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ("hybrid-offline", "listening-disabled"):
                counts = run(1, mode, Path(d) / (mode + ".jsonl"))
                self.assertEqual(counts["turns"], 120)

if __name__ == "__main__":
    unittest.main()
