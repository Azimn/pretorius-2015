import unittest
from pach import Individual
from pach_opinion_reason import OpinionReasonVisit, opinion_reason, REASONS
from pach_opinion_precedence import OpinionPrecedenceVisit
from pach_opinions500 import BANK

class OpinionReasonTest(unittest.TestCase):
    def test_exact_and_after_ack(self):
        for topic,line in REASONS.items():
            for ack in (False,True):
                v=OpinionReasonVisit(Individual(),"v")
                self.assertEqual(BANK[topic].speech,v.turn("What do you think of "+BANK[topic].topic+"?")[0])
                if ack:v.turn("I see your point.")
                r,t=v.turn("Why do you say that?")
                self.assertEqual(line,r)
                self.assertEqual("opinion_reason",t["route"])
                self.assertEqual(0,t["calls"])
                self.assertEqual(("Why do you say that?",line),v.history[-1])
                self.assertFalse(t["verified_fact"])
                self.assertFalse(t["commitment_created"])
                self.assertNotEqual(line,v.turn("Why?")[0])
    def test_guards(self):
        topic="discovery named for its sponsor"
        for q in ('"Why?"',"Why? And why?","Why does my brother say that?","Do not tell me why.","Why"):
            self.assertIsNone(opinion_reason(q,topic,set()))
        self.assertIsNone(opinion_reason("Why?",topic,{"why"}))
        self.assertIsNone(opinion_reason("Why?","elegant explanation",set()))
    def test_expiry_and_independent_visitors(self):
        for intermediate in ("Never mind.","I am going home.","What do you think of an elegant explanation?"):
            v=OpinionReasonVisit(Individual(),"v")
            v.turn("What do you think of a discovery named for its sponsor?")
            v.turn(intermediate)
            self.assertNotEqual("opinion_reason",v.turn("Why?")[1]["route"])
        v=OpinionReasonVisit(Individual(),"another")
        self.assertNotEqual("opinion_reason",v.turn("Why?")[1]["route"])
    def test_existing_reason(self):
        for cls in (OpinionPrecedenceVisit,OpinionReasonVisit):
            v=cls(Individual(),"v")
            v.turn("What do you think of a polished instrument?")
            self.assertEqual("opinion500",v.turn("Why?")[1]["route"])
