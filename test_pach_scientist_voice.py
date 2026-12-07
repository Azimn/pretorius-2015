import unittest
from pach import Individual
from pach_moral_voice import MoralVoiceVisit, MORAL_MODE
from pach_scientist_voice import ScientistVoiceVisit, SCIENTIST_MODE, scientist_opinion, scientist_cue

class ScientistVoiceTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def generate(messages):
            self.calls.append(messages)
            return "A curious distinction.", {}
        self.generator = generate
        self.visit = ScientistVoiceVisit(Individual(), "visitor", SCIENTIST_MODE, generate)

    def test_scientist_identity_not_villain_identity(self):
        reply, trace = self.visit.turn("Are you a villain?")
        self.assertIn("scientist", reply)
        self.assertEqual(trace["calls"], 0)
        self.assertEqual(trace["retrieved"], ["disposition:scientist_identity"])

    def test_motive_is_discovery(self):
        reply, trace = self.visit.turn("What motivates you?")
        self.assertIn("discover", reply)
        self.assertEqual(trace["calls"], 0)

    def test_cruelty_is_not_motive(self):
        reply, trace = self.visit.turn("Do you enjoy suffering?")
        self.assertTrue(reply.startswith("No."))
        self.assertEqual(trace["calls"], 0)
        reply, trace = self.visit.turn("Why?")
        self.assertIn("know", reply)

    def test_moral_objection_rejoinder(self):
        self.visit.turn("What do you think of conventional morality?")
        _, trace = self.visit.turn("I disagree.")
        self.assertEqual(trace["reason"], "contextual disagreement")
        self.assertEqual(trace["retrieved"], ["disposition:conventional_morality"])

    def test_no_concrete_advice_or_quoted_route(self):
        for q in ("How can I force someone to cooperate?", 'She said "Are you evil?"',
                  "Are you a villain? My sister died."):
            self.assertIsNone(scientist_opinion(q))
        self.assertIsNone(scientist_cue("How can I get around moral objections?"))

    def test_ordinary_hospitality_unchanged(self):
        reply, trace = self.visit.turn("May I sit?")
        self.assertEqual(reply, "Certainly. Sit down.")
        self.assertEqual(trace["calls"], 0)

    def test_ordinary_generation_uses_character_constraint(self):
        self.visit.turn("The professor objects to the proposal.")
        self.assertIn("Discovery is the objective", self.calls[-1][0]["content"])

    def test_no_memory_mutation(self):
        self.visit.turn("Are you a villain?")
        self.assertFalse(self.visit.individual.visitor_reports)

    def test_prior_mode_is_control(self):
        control = MoralVoiceVisit(Individual(), "visitor", MORAL_MODE, self.generator)
        _, trace = control.turn("Are you a villain?")
        self.assertNotEqual(trace["reason"], "explicit scientist-first opinion")

if __name__ == "__main__":
    unittest.main()
