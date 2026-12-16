"""Character-conditioned developmental evaluation, not training or a blind trial.

Setting: after Henry's recovery, before agreeing to collaborate again.
Henry is reluctant to resume the work; he has prior professional history
with Pretorius. Opening is original evaluator dialogue, not a film quote.
Only the first utterance is specified. Subsequent utterances must be
chosen by the evaluator after observing actual replies.
"""
import json
import unittest

from pach import Individual
from pach_unified import RecollectionVisit

OPENING = "Pretorius, I had hoped my experiments were behind me. Why have you come?"

class HenryCharacterVisit(unittest.TestCase):
    def test_character_conditioned_opening(self):
        for visitor in ("Henry Frankenstein", "visitor"):
            with self.subTest(visitor=visitor):
                visit = RecollectionVisit(Individual(), visitor)
                reply, trace = visit.turn(OPENING)
                print("HENRY_VISIT " + json.dumps({
                    "visitor_identity": visitor, "turn": 1,
                    "visitor": OPENING, "reply": reply, "trace": trace,
                    "kind": "character_opening" if visitor != "visitor" else "identity_control"
                }, ensure_ascii=False), flush=True)
                self.assertEqual((OPENING, reply), visit.history[-1])
                self.assertEqual(0, trace["calls"])

if __name__ == "__main__":
    unittest.main()
