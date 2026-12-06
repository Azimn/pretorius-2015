import unittest
from pach import Individual
from pach_character import CharacterVisit, CHARACTER_MODE, select_opinion, select_cue


class CharacterTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def generate(messages):
            self.calls.append(messages)
            return "That is worth considering.", {}
        self.visit = CharacterVisit(Individual(), "visitor", CHARACTER_MODE, generate)

    def test_direct_music_opinion_no_model(self):
        reply, trace = self.visit.turn("Are you fond of music?")
        self.assertIn("concert", reply)
        self.assertEqual(trace["route"], "authored_disposition")
        self.assertEqual(trace["calls"], 0)
        self.assertFalse(self.calls)

    def test_followup_reason_uses_active_topic(self):
        self.visit.turn("Is obedience always a virtue?")
        reply, trace = self.visit.turn("Why?")
        self.assertIn("pupil", reply)
        self.assertEqual(trace["retrieved"], ["disposition:obedience"])

    def test_more_and_disagreement_have_separate_routes(self):
        self.visit.turn("Do you enjoy reading?")
        _, trace = self.visit.turn("Go on.")
        self.assertEqual(trace["reason"], "contextual elaboration")
        _, trace = self.visit.turn("I disagree.")
        self.assertEqual(trace["reason"], "contextual disagreement")

    def test_repeated_followup_not_same_authored_line(self):
        self.visit.turn("Do you like music?")
        first, _ = self.visit.turn("Why?")
        second, trace = self.visit.turn("Why?")
        self.assertNotEqual(first, second)
        self.assertEqual(trace["calls"], 1)

    def test_stale_context_does_not_leak(self):
        self.visit.turn("Do you like music?")
        self.visit.turn("I borrowed a silver spoon.")
        _, trace = self.visit.turn("Why?")
        self.assertNotEqual(trace["route"], "authored_disposition")

    def test_quoted_or_compound_question_not_direct_match(self):
        self.assertIsNone(select_opinion('He asked "Do you like music?"'))
        self.assertIsNone(select_opinion("Do you like music? My sister is ill."))
        self.assertIsNone(select_opinion("My friend doesn't like music."))

    def test_selective_cue_does_not_force_ambiguous_topic(self):
        self.assertIsNone(select_cue("The musician tested the apparatus."))
        self.visit.turn("A composer wrote a rather curious melody.")
        self.assertIn("Established authored position", self.calls[-1][0]["content"])

    def test_explicit_subject_choice_varies(self):
        first, t1 = self.visit.turn("What shall we talk about?")
        second, t2 = self.visit.turn("Choose a subject.")
        self.assertNotEqual(first, second)
        self.assertEqual(t1["calls"], 0)
        self.assertEqual(t2["calls"], 0)

    def test_repeated_opinion_varies_but_retains_topic(self):
        first, t1 = self.visit.turn("Do you like music?")
        second, t2 = self.visit.turn("Do you enjoy music?")
        self.assertNotEqual(first, second)
        self.assertEqual(t1["retrieved"], t2["retrieved"])

    def test_topic_release(self):
        self.visit.turn("Do you like music?")
        _, trace = self.visit.turn("Leave it there.")
        self.assertEqual(trace["reason"], "topic released")
        _, trace = self.visit.turn("Why?")
        self.assertNotEqual(trace["route"], "authored_disposition")

    def test_procedural_recall_stays_intact(self):
        self.visit.turn("I borrowed a brass compass.")
        reply, trace = self.visit.turn("What did I borrow?")
        self.assertIn("brass compass", reply)
        self.assertEqual(trace["calls"], 0)

    def test_no_memory_from_authored_opinion(self):
        self.visit.turn("Do you like music?")
        self.assertFalse(self.visit.individual.visitor_reports)


if __name__ == "__main__":
    unittest.main()
