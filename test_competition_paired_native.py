"""Paired native competition evaluation; development evidence, not human ratings."""
import json
import unittest
from collections import Counter
from pach_unified import RecollectionVisit
from test_fresh_conversation_20261207 import run_visit, summarize

class CompetitionOff(RecollectionVisit):
    public_competition = False

class CompetitionOn(RecollectionVisit):
    public_competition = True

class CompetitionPairedTest(unittest.TestCase):
    def test_native_paired_replay(self):
        candidate = run_visit(CompetitionOn)
        control = run_visit(CompetitionOff, candidate)
        self.assertGreaterEqual(len(candidate), 60)
        self.assertEqual([r["visitor"] for r in candidate],
                         [r["visitor"] for r in control])
        for label, rows in (("on", candidate), ("off", control)):
            for row in rows:
                self.assertEqual(row["calls"], 0)
                print("COMPETITION_TURN", label, json.dumps(row, ensure_ascii=True))
            metrics = summarize(rows)
            metrics["routes"] = dict(Counter(r["route"] for r in rows))
            print("COMPETITION_RESULT", label, json.dumps(metrics, sort_keys=True))
        for on, off in zip(candidate, control):
            if on["pretorius"] != off["pretorius"]:
                print("COMPETITION_DELTA", json.dumps({"visitor": on["visitor"],
                      "on": on["pretorius"], "off": off["pretorius"]}, ensure_ascii=True))

if __name__ == "__main__":
    unittest.main()
