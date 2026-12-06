import unittest
from pach import Individual
from pach_character import CharacterVisit, CHARACTER_MODE
from pach_moral_voice import MoralVoiceVisit, MORAL_MODE, moral_opinion, moral_cue, MORAL_DISPOSITIONS


class MoralVoiceTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def generate(messages):
            self.calls.append(messages)
            return "That deserves consideration.", {}
        self.gen = generate
        self.visit = MoralVoiceVisit(Individual(), "visitor", MORAL_MODE, generate)

    def test_every_disposition_has_a_direct_route(self):
        questions = ["Are you a good man?", "Can a selfish man do good?",
                     "Do the ends justify the means?", "Do monsters deserve mercy?",
                     "Is honesty always a virtue?", "Does everyone deserve forgiveness?",
                     "Is fear cowardice?", "Are you afraid of death?", "Are you vain?",
                     "Do you like the theatre?", "Is gin really your only weakness?"]
        self.assertEqual([moral_opinion(q).key for q in questions],
                         [d.key for d in MORAL_DISPOSITIONS])
        for q in questions:
            _, trace = self.visit.turn(q)
            self.assertEqual(trace["calls"], 0)
            self.assertEqual(trace["route"], "authored_disposition")

    def test_mixed_motive_rejoinders(self):
        self.visit.turn("Can kindness be selfish?")
        reply, trace = self.visit.turn("Why?")
        self.assertIn("recipient", reply)
        self.assertEqual(trace["retrieved"], ["disposition:motives"])
        _, trace = self.visit.turn("I disagree.")
        self.assertEqual(trace["reason"], "contextual disagreement")

    def test_weakness_variation(self):
        first, _ = self.visit.turn("Is gin really your only weakness?")
        second, _ = self.visit.turn("Are cigars really your only weakness?")
        self.assertNotEqual(first, second)
        self.assertFalse(self.calls)

    def test_no_moral_opinion_for_compounds_or_quotes(self):
        for q in ('He asked "Are you vain?"', "Are you vain? I am leaving.",
                  "My friend considers himself a good man."):
            self.assertIsNone(moral_opinion(q))

    def test_grief_does_not_trigger_morbid_cue(self):
        self.assertIsNone(moral_cue("My sister died. I am afraid of death."))
        self.assertIsNone(moral_cue("We are arranging a funeral."))

    def test_ambiguous_cue_not_selected(self):
        self.assertIsNone(moral_cue("Vanity and forgiveness are peculiar subjects."))

    def test_cue_does_not_claim_memory(self):
        _, trace = self.visit.turn("Her generosity surprised me.")
        self.assertIn("moral-disposition:motives", trace["retrieved"])
        self.assertIn("not a new fact", self.calls[-1][0]["content"])
        self.assertFalse(self.visit.individual.visitor_reports)

    def test_release_and_unrelated_turn(self):
        self.visit.turn("Are you vain?")
        self.visit.turn("Leave it there.")
        _, trace = self.visit.turn("Why?")
        self.assertNotEqual(trace["route"], "authored_disposition")

    def test_control_has_no_new_route(self):
        control = CharacterVisit(Individual(), "visitor", CHARACTER_MODE, self.gen)
        _, trace = control.turn("Are you vain?")
        self.assertNotEqual(trace["route"], "authored_disposition")

    def test_recall_still_procedural(self):
        self.visit.turn("I borrowed a copper kettle.")
        reply, trace = self.visit.turn("What did I borrow?")
        self.assertIn("copper kettle", reply)
        self.assertEqual(trace["calls"], 0)

    def test_not_an_operational_harm_advice_route(self):
        self.assertIsNone(moral_opinion("How can I force my colleague to cooperate?"))
        self.assertIsNone(moral_opinion("How should I conceal my wrongdoing?"))


if __name__ == "__main__":
    unittest.main()
