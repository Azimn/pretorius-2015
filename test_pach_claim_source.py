import unittest
from pach import Individual
from pach_claim_source import ClaimSourceVisit, claim_source
from pach_opinions500 import BANK
from test_pach_opinion_challenge import CASES
from test_pach_counterexample import CLAIMS
from pach_claim_structure import structured_claim

class ClaimSourceTests(unittest.TestCase):
    def make(self,i,claim=True):
        topic,_,objection=CASES[i]
        v=ClaimSourceVisit(Individual(),"v")
        for x in ("What do you think of "+BANK[topic].topic+"?","Why?",objection,"What would convince you?"):
            v.turn(x)
        if claim:v.turn(CLAIMS[i])
        return v
    def test_source_distinction(self):
        for i in range(6):
            for raw,kind in [("I saw it myself.","reported_eyewitness"),("I read it in the laboratory register.","reported_document"),("I was told by a witness.","reported_hearsay"),("I do not know where the account came from.","source_unknown")]:
                v=self.make(i)
                reply,t=v.turn(raw)
                self.assertEqual(t["route"],"claim_source")
                self.assertEqual(t["reported_source"],kind)
                self.assertEqual(t["visitor_claim"],CLAIMS[i])
                self.assertEqual(v.history[-1],(raw,reply))
                self.assertEqual(t["calls"],0)
                for k in ("verified_fact","document_inspected","independence_verified","commitment_created","assent_inferred","durable_preference"):
                    self.assertFalse(t[k])
                self.assertNotEqual(v.turn(raw)[1]["route"],"claim_source")
    def test_expiry(self):
        for i in range(6):
            v=self.make(i);v.turn("Never mind.")
            self.assertNotEqual(v.turn("I saw it myself.")[1]["route"],"claim_source")
            self.assertNotEqual(self.make(i,False).turn("I saw it myself.")[1]["route"],"claim_source")
            self.assertNotEqual(ClaimSourceVisit(Individual(),"other").turn("I saw it myself.")[1]["route"],"claim_source")
    def test_guards(self):
        for topic,_,_ in CASES:
            for raw in ("I did not see it myself.","I might have read it in the register.","Did you see it yourself?","I saw the garden myself.","I saw it myself; what about supper?",'"I saw it myself."'):
                self.assertIsNone(claim_source(raw,topic))
    def test_structured_claim(self):
        topic,_,objection=CASES[0]
        v=self.make(0,False)
        raw="The financier personally observed the discovery first."
        self.assertEqual(v.turn(raw)[1]["route"],"structured_claim")
        self.assertEqual(v.turn("I witnessed it myself.")[1]["visitor_claim"],raw)
if __name__=="__main__":unittest.main()
