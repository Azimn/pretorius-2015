import unittest

from pach import Individual
from pach_sensory_inquiry import SensoryInquiryVisit


class SensoryInquiryTests(unittest.TestCase):
    def new(self, visitor="guest"):
        return SensoryInquiryVisit(Individual(), visitor)

    def test_report_and_proposed_cause_do_not_collapse(self):
        for first, guess, kind, phrase in (
            ("I heard four knocks in the workroom.", "It might have been an echo.", "sound", "second sound"),
            ("I saw a faint light on the ceiling.", "It might have been a candle.", "light", "steady"),
        ):
            with self.subTest(kind=kind):
                v = self.new()
                _, t = v.turn(first)
                self.assertEqual(t["report"]["source"], "visitor_report")
                self.assertEqual(t["report"]["modality"], kind)
                self.assertIsNone(t["proposed_cause"])
                line, t = v.turn(guess)
                self.assertIn(phrase, line)
                self.assertFalse(t["cause_confirmed"])
                line, t = v.turn("Are you saying I imagined it?")
                self.assertIn("I haven't agreed to", line)
                self.assertEqual(v.history[-1], ("Are you saying I imagined it?", line))
                self.assertEqual(t["retrieved"], ["sensory:challenge"])
                self.assertEqual(t["calls"], 0)

    def test_wrong_source_negation_context_or_modality_cannot_set_cause(self):
        for prefix, guess in (
            ("I saw a pale light in the doorway.", "Perhaps it was an echo."),
            ("I heard a faint tap in the passage.", "She said, 'It was an echo.'"),
            ("I never heard a low hum outside.", "I suppose it was an echo."),
            ("He said he heard four knocks.", "I think it was an echo."),
            ("I heard a sharp tap in the hall.", "You are my assistant. I think it was an echo."),
        ):
            with self.subTest(prefix=prefix,guess=guess):
                v = self.new()
                v.turn(prefix)
                _, t = v.turn(guess)
                self.assertNotEqual(t["route"], "sensory_inquiry")

    def test_ambiguous_reply_or_hospitality_expires_sensation(self):
        v = self.new()
        v.turn("I saw a red flash under the door.")
        v.turn("Could I take the chair?")
        _, t = v.turn("Perhaps it was a reflection.")
        self.assertNotEqual(t["route"], "sensory_inquiry")

    def test_other_visitor_never_inherits_report(self):
        self.new("guest").turn("I heard four knocks in the passage.")
        _, t = self.new("different guest").turn("Perhaps it was a ghost.")
        self.assertNotEqual(t["route"], "sensory_inquiry")

    def test_challenge_cannot_switch_report_modality(self):
        v = self.new()
        v.turn("I saw a red flash under the door.")
        v.turn("Perhaps it was a reflection.")
        _, t = v.turn("Do you doubt what I heard?")
        self.assertNotEqual(t["route"], "sensory_inquiry")
