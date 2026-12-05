"""Exercise structural composition and evidence independently of dialogue."""
from copy import deepcopy
import unittest

from proposal_semantics import assess


MIRROR = {
    "entities": {
        "glass": ["plate glass", "pane", "silvered glass"],
        "mirror": ["looking glass", "reflector"],
        "empty_frame": ["bare frame", "frame was empty"],
        "opening": ["opening", "passage", "doorway", "arch"],
        "second_performer": ["second woman", "second actress", "double", "two women"],
        "reflection": ["reflection", "image"],
    },
    "hypotheses": [
        {"id": "no_glass", "relation": "absent", "participants": ["glass"],
         "cues": [["glass"], ["mirror"], ["empty_frame"]], "diagnostics": {"glass_seen": -2}},
        {"id": "doorway", "relation": "explains", "participants": ["opening", "crossing"],
         "cues": [["opening"]], "diagnostics": {"unobstructed_crossing": 1, "obstruction": -1}},
        {"id": "double", "relation": "substitutes", "participants": ["second_performer", "reflection"],
         "cues": [["second_performer"]], "diagnostics": {"late_gesture": 2}},
    ],
    "observations": {"late_gesture": True, "glass_seen": None, "obstruction": None,
                     "unobstructed_crossing": True},
}

VESSEL = {
    "entities": {
        "heat": ["heat", "heated", "flame", "hotter", "temperature"],
        "asymmetry": ["unevenly", "one side", "asymmetric", "on one half"],
        "flaw": ["air pocket", "hidden flaw", "microscopic bubble"],
    },
    "hypotheses": [
        {"id": "uneven_heat", "relation": "causes", "participants": ["thermal_gradient", "fracture"],
         "cues": [["heat", "asymmetry"]], "diagnostics": {"lopsided_flame": 3, "even_temperature": -1}},
        {"id": "material_flaw", "relation": "causes", "participants": ["flaw", "fracture"],
         "cues": [["flaw"]], "diagnostics": {"inclusion_visible": 2}},
    ],
    "observations": {"lopsided_flame": True, "even_temperature": True,
                     "inclusion_visible": False},
}

CHIME = {
    "entities": {
        "wind": ["gust", "breeze", "wind"],
        "clockwork": ["timer", "clockwork", "clock mechanism"],
    },
    "hypotheses": [
        {"id": "air_trigger", "relation": "causes", "participants": ["wind", "chime"],
         "cues": [["wind"]], "diagnostics": {"still_air": -2, "outside_sash_open": 1}},
        {"id": "timed_trigger", "relation": "causes", "participants": ["clockwork", "chime"],
         "cues": [["clockwork"]], "diagnostics": {"periodic": 2}},
    ],
    "observations": {"still_air": True, "outside_sash_open": None, "periodic": True},
}


class TestProposalSemantics(unittest.TestCase):
    def one(self, text, case):
        (row,) = assess(text, case)
        return row

    def test_absence_paraphrases_share_relation_and_participant(self):
        for phrase in (
            "The mirror wasn't really a mirror.",
            "Perhaps there was no glass.",
            "That frame was empty.",
            "I suspect it was just an unfilled looking glass.",
        ):
            with self.subTest(phrase=phrase):
                row = self.one(phrase, MIRROR)
                self.assertEqual((row.hypothesis, row.proposition.relation), ("no_glass", "absent"))
                self.assertEqual(row.proposition.participants, ("glass",))
                self.assertTrue(row.proposition.polarity)
                self.assertEqual(row.judgment, "unresolved")

    def test_distinguishes_explanatory_hypotheses_and_polarity(self):
        doorway = self.one("Could the frame itself have been an opening?", MIRROR)
        double = self.one("Perhaps you mistook a second woman for a reflection.", MIRROR)
        denied = self.one("I don't think it was a double.", MIRROR)
        self.assertEqual((doorway.hypothesis, doorway.proposition.modality), ("doorway", "question"))
        self.assertEqual(doorway.supports, ("unobstructed_crossing",))
        self.assertEqual((double.hypothesis, double.supports), ("double", ("late_gesture",)))
        self.assertEqual(double.proposition.modality, "tentative")
        self.assertEqual((denied.proposition.polarity, denied.judgment), (False, "contradicted"))

    def test_multiple_alternatives_inherit_modality_without_conflating(self):
        rows = assess("Could it have been a passage or a double?", MIRROR)
        self.assertEqual([row.hypothesis for row in rows], ["doorway", "double"])
        self.assertTrue(all(row.proposition.modality == "question" for row in rows))

    def test_discriminates_claims_in_experimental_domain(self):
        uneven = self.one("Perhaps one side got hotter than the other.", VESSEL)
        flaw = self.one("I suspect a microscopic bubble made it crack.", VESSEL)
        self.assertEqual((uneven.hypothesis, uneven.judgment, uneven.balance), ("uneven_heat", "mixed", 2))
        self.assertEqual(uneven.supports, ("lopsided_flame",))
        self.assertEqual(uneven.contradicts, ("even_temperature",))
        self.assertEqual((flaw.hypothesis, flaw.judgment), ("material_flaw", "contradicted"))

    def test_same_claim_changes_with_case_observations_not_words(self):
        observations = deepcopy(CHIME)
        observations["observations"]["periodic"] = False
        phrase = "It must have been a disguised timer."
        original = self.one(phrase, CHIME)
        changed = self.one(phrase, observations)
        self.assertEqual(original.proposition, changed.proposition)
        self.assertEqual((original.judgment, changed.judgment), ("supported", "contradicted"))
        wind = self.one("A breeze might have set it off.", CHIME)
        self.assertEqual(wind.contradicts, ("still_air",))
        self.assertNotIn("outside_sash_open", (*wind.supports, *wind.contradicts))

    def test_preserves_observations_and_rejects_unrelated_or_unbounded(self):
        initial = deepcopy(MIRROR)
        for phrase in ("I read a book about two women today.", "A second woman.",
                       "I think something stranger happened.", "mirror " * 900):
            self.assertEqual(assess(phrase, MIRROR), ())
        self.assertEqual(assess("Perhaps one half was hotter than the other.", MIRROR), ())
        self.assertEqual(MIRROR, initial)

    def test_short_contextual_questions_and_scoped_alternative_negation(self):
        row = self.one("A double?", MIRROR)
        self.assertEqual((row.hypothesis, row.proposition.modality), ("double", "question"))
        rows = assess("It was not a passage or a double.", MIRROR)
        self.assertEqual([x.proposition.polarity for x in rows], [False, False])
        rows = assess("It was not a passage, maybe a double.", MIRROR)
        self.assertEqual([x.proposition.polarity for x in rows], [False, True])

    def test_uncertainty_does_not_negate_the_proposed_explanation(self):
        row = self.one("It was not necessarily a double.", MIRROR)
        self.assertTrue(row.proposition.polarity)
        self.assertEqual(row.proposition.modality, "tentative")
        self.assertEqual(assess("The conductor said: 'The mirror was empty.'", MIRROR), ())

    def test_contextual_correction_is_not_an_assertion_of_opposite(self):
        row = self.one("No, there was real glass after all.", MIRROR)
        self.assertFalse(row.proposition.polarity)
        row = self.one("No glass at all.", MIRROR)
        self.assertTrue(row.proposition.polarity)

    def test_observed_absence_is_not_missing_evidence(self):
        absent = deepcopy(MIRROR)
        absent["observations"]["glass_seen"] = False
        row = self.one("There wasn't any glass.", absent)
        self.assertEqual((row.judgment, row.supports), ("supported", ("glass_seen",)))
        inverse = self.one("There was real glass in it.", absent)
        self.assertEqual((inverse.proposition.polarity, inverse.judgment),
                         (False, "contradicted"))


if __name__ == "__main__":
    unittest.main()
