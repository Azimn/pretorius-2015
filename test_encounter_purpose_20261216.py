"""Paired scene eligibility controls; developmental probes, not fresh interviews."""
import json
import unittest
from pach import Individual
from pach_unified import RecollectionVisit, EncounterContext

HENRY = "Henry Frankenstein"
DOCTOR = "Doctor Pretorius"

class EncounterPurpose(unittest.TestCase):
    def visit(self, speaker=HENRY, encounter=None):
        return RecollectionVisit(Individual(), speaker, encounter=encounter)

    def turn(self, visit, raw):
        before = visit.trust
        reply, trace = visit.turn(raw)
        print("ENCOUNTER_PURPOSE " + json.dumps(dict(visitor=visit.visitor,
              input=raw, reply=reply, trace=trace)), flush=True)
        self.assertEqual(0, trace["calls"])
        self.assertEqual((raw, reply), visit.history[-1])
        self.assertLessEqual(visit.trust, before + 1)
        return reply, trace

    def test_explicit_goal_versus_no_goal(self):
        scene = EncounterContext(HENRY, HENRY, DOCTOR, "scientific_collaboration")
        for raw in ("Why have you come?", "What brings you here?", "Why are you here?"):
            with self.subTest(raw=raw):
                reply, trace = self.turn(self.visit(encounter=scene), raw)
                self.assertEqual("encounter_purpose", trace["route"])
                self.assertIn("working together", reply)
                for visitor in (HENRY, "visitor"):
                    _, control = self.turn(self.visit(visitor), raw)
                    self.assertNotEqual("encounter_purpose", control["route"])

    def test_role_and_attribution_controls(self):
        reverse = EncounterContext(HENRY, DOCTOR, HENRY, "scientific_collaboration")
        _, trace = self.turn(self.visit(encounter=reverse), "Why have you come?")
        self.assertNotEqual("encounter_purpose", trace["route"])
        scene = EncounterContext(HENRY, HENRY, DOCTOR, "scientific_collaboration")
        for raw in ('Elizabeth asked, "Why have you come?"', "Why has Elizabeth come?",
                    "I am not asking why you have come.", "What do you like to drink?"):
            _, trace = self.turn(self.visit(encounter=scene), raw)
            self.assertNotEqual("encounter_purpose", trace["route"])
        with self.assertRaises(ValueError):
            self.visit("visitor", scene)

    def test_selected_history_and_repetition(self):
        scene = EncounterContext(HENRY, HENRY, DOCTOR, "scientific_collaboration")
        visit = self.visit(encounter=scene)
        first, one = self.turn(visit, "Why have you come?")
        second, two = self.turn(visit, "What is the purpose of your visit?")
        self.assertEqual("encounter_purpose", one["route"])
        self.assertEqual("encounter_purpose", two["route"])
        self.assertNotEqual(first, second)
        self.assertEqual(2, len(visit.history))

if __name__ == "__main__":
    unittest.main()
