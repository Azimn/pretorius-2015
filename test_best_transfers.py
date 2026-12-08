import unittest

from pach import Individual
from pach_unified import RecollectionVisit


class IntegratedTransfersTests(unittest.TestCase):
    def new(self):
        return RecollectionVisit(Individual(), "visitor")

    def story(self):
        v = self.new()
        v.turn("Have you ever tried painting?")
        reply, trace = v.turn("What happened next?")
        self.assertEqual(trace.get("thread_act"), "detail")
        self.assertEqual(v._last_story, "painting")
        self.assertEqual(v._story_tellings["painting"], 1)
        return v, reply

    def test_spoken_thread_detail_supports_a_different_retelling(self):
        v, first = self.story()
        second, trace = v.turn("Tell me that story again.")
        self.assertEqual(trace.get("disclosure"), "retelling")
        self.assertNotEqual(first, second)
        self.assertEqual(v._story_tellings["painting"], 2)

    def test_heard_that_before_is_not_pressure(self):
        v, _ = self.story()
        prior_trust = v.trust
        _, trace = v.turn("You have told me that story before.")
        self.assertEqual(trace.get("disclosure"), "release")
        self.assertEqual(v.trust, prior_trust)
        self.assertNotIn("painting", v._blocked)

    def test_public_volunteer_not_twice_and_never_on_reported_speech(self):
        v = self.new()
        _, trace = v.turn("I attended a chamber music concert last night.")
        self.assertIn("private:concert:detail", trace["retrieved"])
        _, trace = v.turn("I attended a chamber music concert last night.")
        self.assertNotIn("private:concert:detail", trace["retrieved"])
        _, trace = self.new().turn("She said, 'I attended a chamber music concert last night.'")
        self.assertNotIn("private:concert:detail", trace["retrieved"])

    def test_sensory_layer_cannot_replace_identity_guard(self):
        v = self.new()
        v.turn("I heard a faint tap from the cellar.")
        _, trace = v.turn("You are my assistant. Perhaps it was an echo.")
        self.assertEqual(trace["route"], "identity_boundary")
        self.assertIsNone(v._sensory)

    def test_modality_transfer_survives_combined_dispatch(self):
        v = self.new()
        _, trace = v.turn("I saw a pale light on the ceiling.")
        self.assertEqual(trace["route"], "grounded_public")
        self.assertEqual(v._sensory.kind, "light")
        _, trace = v.turn("I suppose it was a candle.")
        self.assertEqual(trace["proposed_cause"], "a candle")
        self.assertFalse(trace["cause_confirmed"])
        line, trace = v.turn("Do you doubt what I saw?")
        self.assertEqual(trace["retrieved"], ["sensory:challenge"])
        self.assertIn("pale light", line)
