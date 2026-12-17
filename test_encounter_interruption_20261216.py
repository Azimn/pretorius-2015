"""Regression for scene goal continuity across unrelated turns.
Development probes, not an adaptive interview or human validation.
MINIMUS seam: immutable encounter purpose must survive unrelated dialogue.
"""
import unittest
from pach import Individual
from pach_unified import EncounterContext, RecollectionVisit

class EncounterContinuity(unittest.TestCase):
    def test_interruption_preserves_goal(self):
        henry = "Henry Frankenstein"
        scene = EncounterContext(henry, henry, "Doctor Pretorius",
                                 "scientific_collaboration")
        visit = RecollectionVisit(Individual(), henry, encounter=scene)
        for utterance in ("Why have you come?", "What do you like to drink?",
                          "What is the purpose of your visit?"):
            reply, trace = visit.turn(utterance)
            print(repr((utterance, reply, trace)))
            self.assertEqual(0, trace["calls"])
            self.assertEqual((utterance, reply), visit.history[-1])
            self.assertEqual(scene, visit.encounter)
            if utterance.endswith("visit?") or utterance.startswith("Why"):
                self.assertEqual("encounter_purpose", trace["route"])
            else:
                self.assertNotEqual("encounter_purpose", trace["route"])
        self.assertNotEqual(visit.history[0][1], visit.history[-1][1])

if __name__ == "__main__":
    unittest.main()
