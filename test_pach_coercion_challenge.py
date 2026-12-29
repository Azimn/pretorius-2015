import unittest
from pach import Individual
from pach_coercion_challenge import CoercionChallengeVisit, choice_objection, TOPIC
from pach_ordinary_reason import OrdinaryReasonVisit
from pach_opinion_challenge import CHALLENGES
from pach_challenge_evidence import PROOFS

class CoercionTests(unittest.TestCase):
    def test_actual_reason_challenge_criterion(self):
        for raw in ("But he offered him a choice.", "But he was given a choice."):
            v = CoercionChallengeVisit(Individual(), "Visitor")
            v.turn("What do you think of genteel coercion?")
            v.turn("Why?")
            r,t=v.turn(raw)
            self.assertEqual((r,t["route"]), (CHALLENGES[TOPIC][1],"opinion_challenge"))
            self.assertFalse(t["verified_fact"])
            self.assertFalse(t["assent_inferred"])
            r,t=v.turn("What would convince you?")
            self.assertEqual((r,t["route"]),(PROOFS[TOPIC][0],"challenge_evidence"))
    def test_negative_phrases_and_topic(self):
        for raw in ('He said, "But he offered him a choice."',
                    "But he never offered him a choice.","But he offered him a choice?",
                    "But he offered him a choice. What about supper?",
                    "But he offered him a choice of wine."):
            self.assertFalse(choice_objection(raw, TOPIC))
        self.assertFalse(choice_objection("But he offered him a choice.", "apprentice who talks back"))
    def test_custody(self):
        for inputs in ([], ["What do you think of genteel coercion?"],
                       ["What do you think of genteel coercion?","Why?","What do you think of gin before breakfast?"],
                       ["What do you think of genteel coercion?","Why?","But he offered a choice."]):
            a,b=OrdinaryReasonVisit(Individual(),"Visitor"),CoercionChallengeVisit(Individual(),"Visitor")
            for q in inputs+["But he offered him a choice."]:
                x,t=a.turn(q);y,u=b.turn(q);t.pop("elapsed_ms",None);u.pop("elapsed_ms",None)
                self.assertEqual((x,t),(y,u))
