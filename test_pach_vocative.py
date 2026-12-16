import unittest

from pach import Individual
from pach_ordinary_proposal import OrdinaryProposalVisit, VocativeVisit


class TestVocative(unittest.TestCase):
    def test_replays_recognition_without_erasing_the_utterance(self):
        visit = VocativeVisit(Individual(), "visitor")
        report = "I heard a faint tap from the cellar, Doctor."
        line, trace = visit.turn(report)
        self.assertEqual(trace["route"], "sensory_inquiry")
        self.assertEqual(visit.history[-1], (report, line))
        _, trace = visit.turn("Perhaps it was an echo, Doctor.")
        self.assertEqual(trace["route"], "sensory_inquiry")
        _, trace = visit.turn("Would bare shelves change what I heard, Doctor?")
        self.assertEqual(trace["route"], "sensory_followthrough")
        self.assertFalse(trace["cause_confirmed"])

    def test_raw_input_is_preserved_on_repair_and_non_vocatives_match_baseline(self):
        for utterance in (
            "She said, ‘I heard a faint tap from the cellar, Doctor.’",
            "I heard a faint tap from the cellar doctor.",
            "I heard a faint tap from the cellar, Doctor. May I take a chair?",
            "I did not hear a tap from the cellar, Doctor.",
        ):
            with self.subTest(utterance=utterance):
                a, b = (typ(Individual(), "visitor") for typ in (OrdinaryProposalVisit, VocativeVisit))
                for text in (utterance, "Perhaps it was an echo."):
                    ar, at = a.turn(text)
                    br, bt = b.turn(text)
                    self.assertEqual((ar, at["route"]), (br, bt["route"]))
                    self.assertEqual(b.history[-1], (text, br))

    def test_literal_surface_is_not_global_normalization(self):
        v = VocativeVisit(Individual(), "visitor")
        self.assertEqual(v._recognition_text("That surprised me, Doctor?"), "That surprised me?")
        for raw in ('Doctor, that surprised me.', 'That, Doctor, surprised me.',
                    'She said "now", Doctor.', "That surprised me, Doctor",
                    "Quite. That surprised me, Doctor!", "Bare shelves, not carpet, Doctor."):
            self.assertEqual(v._recognition_text(raw), raw)
