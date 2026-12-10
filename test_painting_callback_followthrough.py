"""Regression for public painting callback: reuse the existing scientific bridge."""
import unittest
from test_sustained_public_initiative import Visit

class PaintingCallbackFollowthrough(unittest.TestCase):
    def prepare(self):
        v = Visit()
        for utterance in ("I enjoy painting.", "How so?", "What is the time?",
                          "I have a blue coat.", "Can a measurement be misleading?"):
            reply, trace = v.turn(utterance)
        self.assertEqual(trace.get("initiative_kind"), "callback")
        return v

    def test_followthrough(self):
        for phrase in ("How can you avoid that?", "How would you prevent that?",
                       "How do you guard against that?"):
            v = self.prepare()
            reply, trace = v.turn(phrase)
            self.assertEqual(trace.get("initiative_kind"), "followup")
            self.assertEqual(trace.get("calls"), 0)
            self.assertIn("observed", reply)

    def test_controls(self):
        for phrase in ('He asked, "How can you avoid that?"',
                       "I am not asking how you can avoid that.",
                       "My brother wonders how you can avoid that.",
                       "I'd rather not discuss it."):
            v = self.prepare()
            self.assertNotEqual(v.turn(phrase)[1].get("initiative_kind"), "followup")
            self.assertNotEqual(v.turn("How can you avoid that?")[1].get("initiative_kind"), "followup")


class NaturalHistoryCallbackFollowthrough(unittest.TestCase):
    def prepare(self):
        v = Visit()
        for utterance in ("We sell books on natural history.", "Which creatures?",
                          "What is the time?", "I have a blue coat.",
                          "Must an animal have a nervous system?"):
            reply, trace = v.turn(utterance)
        self.assertEqual(trace.get("initiative_kind"), "callback")
        return v

    def test_followthrough(self):
        for phrase in ("How does it manage without nerves?",
                       "How can it live without nerves?",
                       "How does a sponge live without a nervous system?"):
            v = self.prepare()
            reply, trace = v.turn(phrase)
            self.assertEqual(trace.get("initiative_kind"), "followup")
            self.assertEqual(trace.get("calls"), 0)
            self.assertIn("cells", reply)

    def test_controls(self):
        for phrase in ('He asked, "How can it live without nerves?"',
                       "I am not asking how it can live without nerves.",
                       "My brother wonders how it can live without nerves.",
                       "I'd rather not discuss it."):
            v = self.prepare()
            self.assertNotEqual(v.turn(phrase)[1].get("initiative_kind"), "followup")
            self.assertNotEqual(v.turn("How can it live without nerves?")[1].get("initiative_kind"), "followup")
        self.assertNotEqual(Visit().turn("How can it live without nerves?")[1].get("initiative_kind"), "followup")


class TheatreCallbackFollowthrough(unittest.TestCase):
    def prepare(self):
        v = Visit()
        for utterance in ("I enjoy the theatre.", "What do you mean?",
                          "What is the time?", "I have a blue coat.",
                          "Is popularity evidence?"):
            reply, trace = v.turn(utterance)
        self.assertEqual(trace.get("initiative_kind"), "callback")
        return v

    def test_followthrough(self):
        for phrase in ("What would convince you?", "What would count as evidence?",
                       "What would prove it?"):
            v = self.prepare()
            reply, trace = v.turn(phrase)
            self.assertEqual(trace.get("initiative_kind"), "followup")
            self.assertEqual(trace.get("calls"), 0)
            self.assertIn("repeated", reply)
            self.assertEqual(v.history[-1][1], reply)

    def test_controls(self):
        for phrase in ('He asked, "What would convince you?"',
                       "I am not asking what would convince you.",
                       "My brother wonders what would convince you.",
                       "I'd rather not discuss it.", "What is the time?"):
            v = self.prepare()
            self.assertNotEqual(v.turn(phrase)[1].get("initiative_kind"), "followup")
            self.assertNotEqual(v.turn("What would convince you?")[1].get("initiative_kind"), "followup")
        self.assertNotEqual(Visit().turn("What would convince you?")[1].get("initiative_kind"), "followup")


class CallbackOwnershipRegression(unittest.TestCase):
    """A reported or rejected bridge must not activate an earlier subject."""
    def prepared(self):
        v = Visit()
        for utterance in ("I enjoy the theatre.", "What do you mean?",
                          "What is the time?", "I have a blue coat."):
            v.turn(utterance)
        return v

    def test_bridge_ownership(self):
        for phrase in ('He asked, "Is popularity evidence?"',
                       "My brother wonders whether popularity is evidence.",
                       "I am not asking whether popularity is evidence.",
                       "Is popularity evidence? I would rather not discuss it."):
            with self.subTest(phrase=phrase):
                v = self.prepared()
                self.assertNotEqual(v.turn(phrase)[1].get("initiative_kind"), "callback")
                self.assertNotEqual(v.turn("What would convince you?")[1].get("initiative_kind"), "followup")

    def test_direct_bridge_and_followup(self):
        for phrase in ("Does popularity prove anything?",
                       "Does a popular theory have to be true?"):
            with self.subTest(phrase=phrase):
                v = self.prepared()
                reply, trace = v.turn(phrase)
                self.assertEqual(trace.get("initiative_kind"), "callback")
                self.assertIn("Applause", reply)
                reply, trace = v.turn("What would convince you?")
                self.assertEqual(trace.get("initiative_kind"), "followup")
                self.assertEqual(trace.get("calls"), 0)
                self.assertIn("repeated", reply)


    def test_consensus_paraphrases(self):
        for phrase in ("Does widespread agreement make a theory true?",
                       "Is something true just because everyone believes it?",
                       "Does everyone agreeing make it true?"):
            with self.subTest(phrase=phrase):
                v = self.prepared()
                reply, trace = v.turn(phrase)
                self.assertEqual(trace.get("initiative_kind"), "callback")
                self.assertIn("Applause", reply)
                reply, trace = v.turn("What would count as evidence?")
                self.assertEqual(trace.get("initiative_kind"), "followup")
                self.assertIn("repeated", reply)
                self.assertEqual(trace.get("calls"), 0)

    def test_consensus_paraphrase_controls(self):
        for phrase in ('He asked, "Does everyone agreeing make it true?"',
                       "I am not asking whether widespread agreement makes a theory true.",
                       "My brother wonders if everyone agreeing makes it true.",
                       "Does everyone agreeing make it true? I would rather not discuss it."):
            with self.subTest(phrase=phrase):
                v = self.prepared()
                self.assertNotEqual(v.turn(phrase)[1].get("initiative_kind"), "callback")
                self.assertNotEqual(v.turn("What would count as evidence?")[1].get("initiative_kind"), "followup")
        self.assertNotEqual(Visit().turn("Does everyone agreeing make it true?")[1].get("initiative_kind"), "callback")
