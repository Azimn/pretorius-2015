import unittest
from pach import Individual
from pach_challenge_evidence import ChallengeEvidenceVisit, challenge_evidence, PROOFS
from pach_opinion_challenge import CHALLENGES
from pach_opinions500 import BANK
from test_pach_opinion_challenge import CASES

class ChallengeEvidenceTests(unittest.TestCase):
    def visit(self,topic,objection):
        v=ChallengeEvidenceVisit(Individual(),"visitor")
        v.turn("What do you think of "+BANK[topic].topic+"?")
        v.turn("Why?")
        if objection:self.assertEqual(v.turn(objection)[1]["route"],"opinion_challenge")
        return v

    def test_bounded_evidence(self):
        for topic,objection,variant in CASES:
            for dissent in (False,True):
                for ask,kind,idx in (("What would convince you?","criterion",0),("What would count as evidence?","criterion",0),("Can you give me a concrete example?","hypothetical_example",1)):
                    v=self.visit(topic,variant)
                    if dissent:v.turn("I am still not convinced.")
                    line,t=v.turn(ask)
                    self.assertEqual((line,t["route"],t["evidence_kind"]),(PROOFS[topic][idx],"challenge_evidence",kind))
                    self.assertEqual(CHALLENGES[topic][1],t["basis_challenge"])
                    self.assertEqual((ask,line),v.history[-1])
                    self.assertEqual(0,t["calls"])
                    for k in ("verified_fact","durable_preference","commitment_created","assent_inferred"):
                        self.assertFalse(t[k])
                    self.assertNotEqual(v.turn(ask)[1]["route"],"challenge_evidence")

    def test_expired_or_other_context(self):
        for topic,q,var in CASES:
            for pivot in (None,"Never mind.","I see your point.","What do you think of gin before breakfast?","I still disagree."):
                v=self.visit(topic,q if pivot else None)
                if pivot:v.turn(pivot)
                if pivot=="I still disagree.":v.turn("Never mind.")
                self.assertNotEqual(v.turn("What would convince you?")[1]["route"],"challenge_evidence")
            self.assertNotEqual(ChallengeEvidenceVisit(Individual(),"other").turn("What would convince you?")[1]["route"],"challenge_evidence")

    def test_not_a_question_or_compound(self):
        for topic,q,var in CASES:
            for raw in ('"What would convince you?"',"What would convince you? What about supper?","I don't want an example.","He asked what would convince you.","Can you show me your actual records?","Can you give me a concrete example of supper?"):
                self.assertIsNone(challenge_evidence(raw,topic))
        self.assertIsNone(challenge_evidence("What would convince you?","unknown"))
