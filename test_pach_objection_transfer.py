import unittest
from pach import Individual
from pach_objection_transfer import ObjectionTransferVisit, ordinary_objection, SHAPES
from pach_coercion_challenge import CoercionChallengeVisit
from pach_opinion_challenge import CHALLENGES
from pach_challenge_evidence import PROOFS
class ObjectionTransferTests(unittest.TestCase):
    def test_unfrozen_combinations(self):
        for topic,q in zip(SHAPES, (
            "But the sponsor purchased the apparatus.",
            "But it is a good thing when the experiment agrees.",
            "But surely the boy could be mistaken.",
            "But the professor has more training.",
            "But he had an alternative.",
            "But surely the prospect justifies the climb.",
        )):
            v=ObjectionTransferVisit(Individual(),"Visitor")
            v.turn("What do you think of "+topic+"?")
            v.turn("Why?")
            r,t=v.turn(q)
            self.assertEqual((r,t["route"]),(CHALLENGES[topic][1],"opinion_challenge"))
            self.assertFalse(t["verified_fact"])
            self.assertFalse(t["assent_inferred"])
            r,t=v.turn("Can you give me a concrete example?")
            self.assertEqual((r,t["route"]),(PROOFS[topic][1],"challenge_evidence"))
    def test_inappropriate_inference(self):
        for raw in ("But he had no alternative.", "But he had an alternative?",
                    'She said "But he had an alternative."', "But he had an alternative. Bring tea.",
                    "But he had an alternative route upstairs."):
            self.assertFalse(ordinary_objection(raw,"genteel coercion"))
        self.assertFalse(ordinary_objection("But he had an alternative.","tall tower as a place to work"))
    def test_actor_and_turn_custody(self):
        a=ObjectionTransferVisit(Individual(),"Alice")
        b=ObjectionTransferVisit(Individual(),"Beatrice")
        a.turn("What do you think of genteel coercion?")
        a.turn("Why?")
        self.assertNotEqual(b.turn("But he had an alternative.")[1]["route"],"opinion_challenge")
        self.assertEqual(a.turn("But he had an alternative.")[1]["route"],"opinion_challenge")
        self.assertNotEqual(a.turn("But he had an alternative.")[1]["route"],"opinion_challenge")
