import unittest

from proposition_visit import TrialVisit


class TrialVisitTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.t = TrialVisit(lambda q, reset: self.calls.append((q, reset)) or "A native reply.", idle_seconds=10)

    def test_unseen_claim_does_not_reveal_story(self):
        reply, trace = self.t.reply("There may have been no glass.", 1)
        self.assertEqual((reply, trace["kind"]), ("A native reply.", "native"))

    def test_new_scenario_reuses_proposition_engine(self):
        self.t.reply("Tell me about the stopped clock.", 1)
        _, trace = self.t.reply("Could a wheel have jammed?", 2)
        self.assertEqual(trace["assessments"][0]["proposition"]["relation"], "causes")
        self.assertEqual(trace["assessments"][0]["judgment"], "supported")
        _, trace = self.t.reply("What if it was out of wind?", 3)
        self.assertEqual(trace["assessments"][0]["judgment"], "contradicted")

    def test_distinct_mirror_hypotheses_and_grounded_followup(self):
        self.t.reply("Tell me about the mirror.", 0)
        _, trace = self.t.reply("Could it have been a passage, or was there another performer?", 1)
        self.assertEqual({a["hypothesis"] for a in trace["assessments"]}, {"opening", "double"})
        reply, trace = self.t.reply("What evidence do you have?", 2)
        self.assertIn("hand", reply)
        self.assertEqual(trace["kind"], "evidence_followup")

    def test_interruption_and_explicit_return_preserve_assessment(self):
        self.t.reply("Tell me about the stopped clock.", 1)
        self.t.reply("Perhaps something jammed.", 2)
        self.t.reply("By the way, how do you take your tea?", 3)
        reply, trace = self.t.reply("Back to the clock; which explanation?", 4)
        self.assertEqual(trace["kind"], "resumed")
        self.assertIn("tilted", reply)
        _, trace = self.t.reply("Back to the clock: maybe a spring failed.", 5)
        self.assertEqual(trace["assessments"][0]["hypothesis"], "lost_power")

    def test_a_disavowal_is_not_the_referenced_proposition(self):
        self.t.reply("Tell me about the mirror.", 1)
        _, trace = self.t.reply("I'm not claiming there were two women.", 2)
        self.assertNotEqual(trace["kind"], "proposition")

    def test_genuine_farewell_overrides_prior_argument(self):
        _, trace = self.t.reply("That still seems plausible. Good night, Doctor.", 2)
        self.assertEqual(trace["kind"], "farewell")

    def test_idle_is_bounded_and_stops_after_departure(self):
        self.t.reply("Tell me about the mirror.", 0)
        self.t.reply("Perhaps another woman stood there.", 1)
        self.assertIsNone(self.t.idle(10))
        self.assertEqual(self.t.idle(11)[1]["kind"], "idle_initiative")
        self.assertIsNone(self.t.idle(25))
        self.t.reply("Goodbye.", 26)
        self.assertIsNone(self.t.idle(99))

    def test_explicit_closure_prevents_stale_story_interpretation(self):
        self.t.reply("Tell me about the mirror.", 1)
        self.t.reply("Leave it alone.", 2)
        _, trace = self.t.reply("Perhaps there were two women.", 3)
        self.assertEqual(trace["kind"], "native")
        self.assertEqual(self.calls[-1][1], True)


if __name__ == "__main__":
    unittest.main()
