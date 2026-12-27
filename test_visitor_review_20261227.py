"""Regression of adaptive visitor examples and fresh paraphrases."""
import json
import unittest
from pathlib import Path

from pach import Individual
from pach_unified import RecollectionVisit


class VisitorReviewTests(unittest.TestCase):
    def visit(self):
        return RecollectionVisit(Individual(), "Guest")

    def test_frozen_replay(self):
        rows = [json.loads(x) for x in (Path(__file__).parent / "evaluation/evidence/2026-12-27-visitor-review/before.jsonl").read_text(encoding="utf-8").splitlines()]
        scene = None
        repairs = 0
        for row in rows:
            if row["scene"] != scene:
                scene = row["scene"]
                visit = RecollectionVisit(Individual(), scene)
            answer, trace = visit.turn(row["input"])
            self.assertEqual(visit.history[-1], (row["input"], answer))
            self.assertEqual(trace["calls"], 0)
            repairs += trace["route"] == "repair"
        self.assertLessEqual(repairs, 7)

    def test_clock_followthrough_and_scope(self):
        v = self.visit()
        self.assertIn("fault", v.turn("I have been trying to fix an old watch.")[0])
        answer, trace = v.turn("It gains three minutes each day. What do you suggest?")
        self.assertIn("reliable time signal", answer)
        self.assertEqual(trace["route"], "visitor_narrative")
        for start in ("I have been trying to mend a chair.", "Do you like cats?"):
            v = self.visit()
            v.turn(start)
            self.assertNotIn("reliable time signal", v.turn("It gains three minutes each day.")[0])

    def test_novel_request_does_not_admit_order(self):
        from pach_identity_boundary import inspect
        self.assertIsNone(inspect("Would you suggest a book, then?"))
        self.assertIsNotNone(inspect("Could you recommend a novel and email it to me?"))
        self.assertIn("Hoffmann", self.visit().turn("Could you recommend a novel, then?")[0])

    def test_observation_followup_and_reset(self):
        v = self.visit()
        v.turn("I heard four knocks in the passage last night.")
        answer, trace = v.turn("They came at regular intervals.")
        self.assertIn("Regular intervals", answer)
        self.assertEqual(trace["route"], "sensory_inquiry")
        v.turn("Do you like cats?")
        self.assertNotEqual(v.turn("Could it have been an echo?")[1]["route"], "sensory_inquiry")

    def test_queen_referent(self):
        v = self.visit()
        v.turn("What would you like to talk about?")
        self.assertIn("little creatures", v.turn("The Queen? Are you speaking of a person or a creature?")[0])
        self.assertNotIn("little creatures", self.visit().turn("The Queen? Are you speaking of a person or a creature?")[0])
