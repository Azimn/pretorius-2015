import unittest
from pach import Individual
from pach_challenge_uptake import ChallengeUptakeVisit, challenge_uptake
from pach_opinion_challenge import CHALLENGES
from pach_opinions500 import BANK
from test_pach_opinion_challenge import CASES

class ChallengeUptakeTest(unittest.TestCase):
    def visit(self, topic, q, *, objection=True):
        v=ChallengeUptakeVisit(Individual(),"v")
        v.turn("What do you think of "+BANK[topic].topic+"?")
        v.turn("Why?")
        if objection:
            self.assertEqual(v.turn(q)[1]["route"],"opinion_challenge")
        return v

    def test_explicit_uptake(self):
        for topic, q, variant in CASES:
            for raw, kind in [("I see your point.","understanding"),("I see what you mean.","understanding"),("I hadn't thought of it that way.","novel_perspective"),("That's a fair distinction.","distinction"),("I'm still not convinced.","continued_dissent"),("I still disagree.","continued_dissent")]:
                v=self.visit(topic,variant)
                line,t=v.turn(raw)
                self.assertEqual(t["route"],"challenge_uptake")
                self.assertEqual(t["uptake_kind"],kind)
                self.assertEqual(t["basis_reply"],CHALLENGES[topic][1])
                self.assertEqual(v.history[-1],(raw,line))
                self.assertEqual(t["calls"],0)
                for k in ("assent_inferred","verified_fact","durable_preference","commitment_created"):
                    self.assertFalse(t[k])
                self.assertNotEqual(v.turn(raw)[1]["route"],"challenge_uptake")

    def test_boundary_controls(self):
        for topic,q,_ in CASES:
            for raw in (None,"Never mind.","What do you think of a polished instrument?"):
                v=self.visit(topic,q,objection=raw is not None)
                if raw:v.turn(raw)
                self.assertNotEqual(v.turn("I am still not convinced.")[1]["route"],"challenge_uptake")
            self.assertNotEqual(ChallengeUptakeVisit(Individual(),"other").turn("I see your point.")[1]["route"],"challenge_uptake")

    def test_no_inferred_agreement(self):
        topic=CASES[0][0]
        for raw in ('"I see your point."',"I see your point. What about supper?","I see your point?","I don't see your point.","I agree.","I might agree.","He sees your point.","I am convinced.","I see your point, but the evidence is wrong."):
            self.assertIsNone(challenge_uptake(raw,topic))
        self.assertIsNone(challenge_uptake("I see your point.","unknown"))
