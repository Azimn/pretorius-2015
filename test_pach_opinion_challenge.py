import unittest
from pach import Individual
from pach_opinion_challenge import OpinionChallengeVisit, opinion_challenge, CHALLENGES
from pach_opinion_reason import OpinionReasonVisit, REASONS
from pach_opinions500 import BANK

CASES = [
("discovery named for its sponsor", "But the sponsor paid for the apparatus.", "But the sponsor financed the apparatus."),
("perfectly obedient experiment", "But surely agreement is a good result.", "But agreement must be a good result."),
("apprentice who talks back", "But the apprentice might be mistaken.", "But the apprentice could be mistaken."),
("discoveries made by amateurs", "But professors have more training.", "But professors are better trained."),
("genteel coercion", "But he offered a choice.", "But he gave him a choice."),
("tall tower as a place to work", "But the view is worth the stairs.", "But the view must be worth the stairs."),
]

class OpinionChallengeTest(unittest.TestCase):
    def test_context_and_paraphrase(self):
        for topic,q,var in CASES:
            for raw in (q,var):
                v=OpinionChallengeVisit(Individual(),"v")
                v.turn("What do you think of "+BANK[topic].topic+"?")
                self.assertEqual(REASONS[topic], v.turn("Why?")[0])
                line,t=v.turn(raw)
                self.assertEqual(CHALLENGES[topic][1],line)
                self.assertEqual(t["route"],"opinion_challenge")
                self.assertEqual(t["basis_reply"],REASONS[topic])
                self.assertFalse(t["verified_fact"])
                self.assertFalse(t["assent_inferred"])
                self.assertFalse(t["commitment_created"])
                self.assertEqual(t["calls"],0)
                self.assertEqual(v.history[-1],(raw,line))
                self.assertNotEqual(v.turn(raw)[1]["route"],"opinion_challenge")

    def test_not_without_delivered_reason(self):
        for topic,q,_ in CASES:
            for intervening in (None,"Never mind.","What do you think of a polished instrument?"):
                v=OpinionChallengeVisit(Individual(),"v")
                v.turn("What do you think of "+BANK[topic].topic+"?")
                if intervening:
                    v.turn("Why?")
                    v.turn(intervening)
                self.assertNotEqual(v.turn(q)[1]["route"],"opinion_challenge")
            v=OpinionChallengeVisit(Individual(),"another")
            self.assertNotEqual(v.turn(q)[1]["route"],"opinion_challenge")

    def test_negative(self):
        for topic,q,_ in CASES:
            for raw in ('"'+q+'"',q+" What about supper?",q[:-1]+"?"):
                self.assertIsNone(opinion_challenge(raw,topic))
        self.assertIsNone(opinion_challenge("But the sponsor did not pay for the apparatus.","discovery named for its sponsor"))
        self.assertIsNone(opinion_challenge(CASES[0][1],CASES[1][0]))
