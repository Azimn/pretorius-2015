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

    def test_henry_response_conditioned_continuation(self):
        # Next visitor move chosen from the observed first reply in
        # run 49899658445, job 153782757999. Reconstruct the prefix in CI.
        # Stop if it changes; never pretend a fixed turn is adaptive.
        visit = RecollectionVisit(Individual(), "Henry Frankenstein")
        reply, trace = visit.turn(OPENING)
        self.assertEqual(0, trace["calls"])
        if reply != "Which part do you want my opinion on?":
            print("HENRY_PREFIX_CHANGED " + json.dumps({"reply": reply, "trace": trace}), flush=True)
            return
        raw = "I am not asking for your opinion. Have you come to persuade me to resume my work?"
        reply, trace = visit.turn(raw)
        print("HENRY_VISIT " + json.dumps({
            "visitor_identity": "Henry Frankenstein", "turn": 2,
            "visitor": raw, "reply": reply, "trace": trace,
            "kind": "response_conditioned_reconstructed_prefix"
        }, ensure_ascii=False), flush=True)
        self.assertEqual((raw, reply), visit.history[-1])
        self.assertEqual(0, trace["calls"])

    def test_henry_after_unrelated_subject_invitation(self):
        visit = RecollectionVisit(Individual(), "Henry Frankenstein")
        prefix = (
            (OPENING, "Which part do you want my opinion on?"),
            ("I am not asking for your opinion. Have you come to persuade me to resume my work?",
             "I haven't quite followed you. Tell me, do you read much?"),
        )
        for raw, expected in prefix:
            reply, trace = visit.turn(raw)
            self.assertEqual(0, trace["calls"])
            if reply != expected:
                print("HENRY_PREFIX_CHANGED " + json.dumps({"reply": reply, "trace": trace}), flush=True)
                return
        # Chosen only after reading turn 2, job 153783257489.
        raw = "What has reading to do with it? Elizabeth and I want to be left in peace."
        reply, trace = visit.turn(raw)
        print("HENRY_VISIT " + json.dumps({
            "visitor_identity": "Henry Frankenstein", "turn": 3,
            "visitor": raw, "reply": reply, "trace": trace,
            "kind": "response_conditioned_reconstructed_prefix"
        }, ensure_ascii=False), flush=True)
        self.assertEqual((raw, reply), visit.history[-1])
        self.assertEqual(0, trace["calls"])

if __name__ == "__main__":
    unittest.main()
