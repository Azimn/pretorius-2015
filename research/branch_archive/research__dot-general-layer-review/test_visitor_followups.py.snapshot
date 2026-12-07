import json
from pathlib import Path
import unittest

from proposition_visit import TrialVisit
from visitor_followups import VisitorFollowups


class VisitorFollowupTests(unittest.TestCase):
    def test_frozen_visits(self):
        visits = json.loads(Path("evaluation/evidence/2026-12-05-followups/frozen-visits.json").read_text())["visits"]
        for visit in visits:
            trial = TrialVisit(lambda q, reset: "Native.", followups=True)
            for n, (q, expected) in enumerate(visit["turns"], 1):
                with self.subTest(visit=visit["id"], q=q):
                    reply, trace = trial.reply(q, n)
                    self.assertEqual(trace["kind"], expected)
                    if expected == "proposition":
                        self.assertEqual({a["hypothesis"]: a["proposition"]["polarity"] for a in trace["assessments"]},
                                         {"no_glass": True, "double": True})
                    if q == "And the latter?" and expected == "evidence_followup":
                        self.assertEqual(trace["hypothesis"], "double")
                    if q == "What did I borrow, then?":
                        self.assertIn("field compass", reply)
                        self.assertNotIn("telescope", reply)

    def test_report_expires_and_is_not_shared(self):
        v = VisitorFollowups()
        v.handle("I found a silver button.")
        self.assertIsNone(VisitorFollowups().handle("What did I find?"))
        for _ in range(13):
            v.handle("How is the weather?")
        self.assertIsNone(v.handle("What did I find?"))

    def test_two_occurrences_not_a_correction_without_evidence(self):
        v = VisitorFollowups()
        self.assertIsNone(v.handle("No, I borrowed an apron, not a sash."))
        v.handle("I found a silver button.")
        v.handle("I found a copper coin.")
        reply, trace = v.handle("What did I find?")
        self.assertEqual(trace["kind"], "visitor_clarification")
        self.assertIn("coin", reply)
        self.assertIn("button", reply)

    def test_possessive_and_clausal_nonassertion(self):
        v = VisitorFollowups()
        v.handle("I lost my blue umbrella.")
        self.assertIsNone(v.handle("I lost a button while he went inside."))
        self.assertIsNone(v.handle("I found a key?"))
        self.assertIsNone(v.handle("I found a note that said hello."))
        self.assertIn("your blue umbrella", v.handle("What did I lose?")[0])

    def test_location_fragment_requires_the_character_to_have_asked(self):
        v = VisitorFollowups()
        self.assertIsNone(v.handle("Under the bench."))
        v.handle("I found a blue marble.")
        reply, trace = v.handle("Under the bench. Its side was chipped.")
        self.assertEqual(trace["kind"], "visitor_location")
        self.assertIn("Under the bench", reply)
        self.assertNotIn("chipped", reply)
        self.assertIn("under the bench", v.handle("Where did I find it?")[0])
        self.assertIn("blue marble", v.handle("Tell me what I found.")[0])

    def test_unmentioned_gender_and_doctor_are_not_inferred(self):
        v = VisitorFollowups()
        v.handle("My friend Jules is a joiner.")
        self.assertIsNone(v.handle("What was he?"))
        self.assertIsNone(v.handle("What were you?"))
        self.assertIn("joiner", v.handle("Who was Jules?")[0])


if __name__ == "__main__":
    unittest.main()
