import unittest
from pach import Individual
from pach_gambit import GambitVisit, GAMBIT_MODE
from pach_legacy import LegacyVisit, LEGACY_MODE, legacy_match, _DATA

class LegacyTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def generate(messages):
            self.calls.append(messages)
            return "A curious thing.", {}
        self.generate = generate
        self.visit = LegacyVisit(Individual(), "visitor", LEGACY_MODE, generate)

    def test_every_imported_rule_has_provenance(self):
        self.assertEqual(len(_DATA["rules"]), 32)
        self.assertEqual(len({r["id"] for r in _DATA["rules"]}), 32)
        self.assertTrue(all(r["source_file"] and r["source_line"] and r["source_pattern"] for r in _DATA["rules"]))

    def test_polite_permission(self):
        reply, t = self.visit.turn("Might I ask you something?")
        self.assertEqual(reply, "By all means.")
        self.assertEqual(t["calls"], 0)
        self.assertEqual(t["retrieved"], ["legacy.social.ask"])

    def test_quoted_and_compound_abstain(self):
        for q in ['He said "Can you fly?"', "Can you fly? My brother is ill.",
                  "I have forgotten the address.", "Are you sure about the vessel?"]:
            self.assertIsNone(legacy_match(q, True), q)

    def test_context_required(self):
        self.assertIsNone(legacy_match("Are you really sure?", False))
        self.visit.turn("Do you like music?")
        reply, t = self.visit.turn("Are you really sure?")
        self.assertEqual(t["calls"], 0)
        self.assertEqual(t["retrieved"][0], "legacy.argument.sure")
        self.assertIn("evidence", reply)

    def test_actual_public_repeat_and_topic(self):
        first, _ = self.visit.turn("Do you like music?")
        reply, trace = self.visit.turn("Could you say that again?")
        self.assertEqual(reply, first)
        self.assertEqual(trace["calls"], 0)
        self.assertEqual(trace["retrieved"][0], "legacy.repeat_previous")
        _, trace = self.visit.turn("Why?")
        self.assertEqual(trace["retrieved"], ["disposition:music"])

    def test_unrequested_repeat_falls_through(self):
        first, _ = self.visit.turn("Can you fly?")
        second, t = self.visit.turn("Can you fly?")
        self.assertNotEqual(first, second)
        self.assertEqual(t["calls"], 1)

    def test_restart_does_not_erase_reports(self):
        self.visit.turn("I borrowed a brass rule.")
        self.visit.turn("Can we begin again?")
        reply, t = self.visit.turn("What did I borrow?")
        self.assertIn("brass rule", reply)
        self.assertEqual(t["route"], "procedural_memory")

    def test_no_admission_from_legacy(self):
        self.visit.turn("How much money do you have?")
        self.assertFalse(self.visit.individual.visitor_reports)

    def test_legacy_opinion_does_not_poison_previous_topic(self):
        self.visit.turn("Do you like music?")
        self.visit.turn("Can you fly?")
        _, trace = self.visit.turn("Why?")
        self.assertNotEqual(trace["route"], "authored_disposition")

    def test_baseline_unchanged(self):
        control = GambitVisit(Individual(), "visitor", GAMBIT_MODE, self.generate)
        _, t = control.turn("Might I ask you something?")
        self.assertNotEqual(t["route"], "legacy_rule")

if __name__ == "__main__":
    unittest.main()
