"""Authored development cases for scientific disagreement, not a human benchmark."""
import json
import unittest

from pach_public_initiative import initiative_candidate, thread_rejoinder
from test_sustained_public_initiative import Visit
from pach import Individual
from pach_unified import RecollectionVisit

OPENERS = (
    "I don't think curiosity justifies every experiment.",
    "Surely there are experiments one ought not perform.",
    "I disagree with you about scientific freedom.",
    "I think there ought to be limits to scientific experiments.",
)

class ExperimentalEthics(unittest.TestCase):
    def test_direct_recognition_and_ownership(self):
        for visitor in OPENERS:
            move = initiative_candidate(visitor, None, set(), 99)
            self.assertIsNotNone(move, visitor)
            self.assertEqual(move[0], "experimental_ethics")
            self.assertIn("actual danger", move[1])
            self.assertIsNone(initiative_candidate(visitor, None, {"experimental_ethics"}, 99))
        for visitor in (
            "My brother disagrees with you about scientific freedom.",
            "I never said curiosity justifies every experiment.",
            'He said, "I disagree with you about scientific freedom."',
            "I agree with you about scientific freedom.",
            "I disagree with you about scientific freedom. I would rather not discuss it.",
            "I lost my father yesterday.",
            "I would rather not discuss experiments.",
        ):
            self.assertIsNone(initiative_candidate(visitor, None, set(), 99), visitor)

    def test_sustained_disagreement(self):
        for opener in OPENERS:
            v = Visit()
            exchanges = [v.turn(t) for t in (
                opener, "Who ought to decide?", "Should the people affected have a say?",
            )]
            self.assertEqual([t["route"] for _, t in exchanges],
                             ["authored_initiative", "initiative_rejoinder", "initiative_rejoinder"])
            self.assertTrue(all(t["calls"] == 0 for _, t in exchanges))
            self.assertEqual([t["initiative_kind"] for _, t in exchanges],
                             ["reactive", "followup", "followup"])
            self.assertIn("consequences", exchanges[1][0])
            self.assertIn("ownership of other people", exchanges[2][0])
            self.assertEqual(len(set(s for s, _ in exchanges)), 3)
            self.assertIsNone(thread_rejoinder("Should the people affected have a say?",
                                               "experimental_ethics", "Unrelated speech."))

    def test_evidence_gambit_accepts_objection(self):
        v = Visit()
        start, trace = v.turn("Do you have a question for me?")
        self.assertEqual(trace["initiative_kind"], "requested")
        line, trace = v.turn("But what if it hurts someone?")
        self.assertEqual(trace["route"], "initiative_rejoinder")
        self.assertIn("injury", line)
        line, trace = v.turn("Would you stop it?")
        self.assertEqual(trace["route"], "initiative_rejoinder")
        self.assertIn("injured person", line)

    def test_context_and_refusal(self):
        for interruption in ("What is the time?", "I'd rather not discuss it.", "I have a blue coat."):
            v = Visit()
            v.turn(OPENERS[0])
            v.turn(interruption)
            self.assertEqual(v.turn("Who ought to decide?")[1]["route"], "repair")
        v = Visit()
        v.turn(OPENERS[0])
        self.assertEqual(v.turn("I'd rather not discuss it.")[1]["route"], "initiative_release")
        self.assertIn("experimental_ethics", v._declined)
        self.assertFalse(v.history[-1][1].endswith("?"))

    def test_native_runtime_diagnostic(self):
        # Parent routes retain precedence; printed evidence is not a quality score.
        v = RecollectionVisit(Individual(), "visitor")
        for visitor in (OPENERS[0], "Who ought to decide?",
                        "Should the people affected have a say?",
                        "I'd rather not discuss it.", "Good night."):
            line, trace = v.turn(visitor)
            self.assertEqual(trace.get("calls"), 0)
            print("EXPERIMENTAL_ETHICS_RUNTIME", json.dumps(dict(
                visitor=visitor, reply=line, route=trace.get("route"),
                calls=trace.get("calls"), initiative=trace.get("initiative_kind"))))

if __name__ == "__main__":
    unittest.main()
