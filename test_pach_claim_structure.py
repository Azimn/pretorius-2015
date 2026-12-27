import unittest
from pach import Individual
from pach_claim_structure import ClaimStructureVisit, structured_claim
from pach_counterexample import COUNTEREXAMPLE, CounterexampleVisit
from pach_opinions500 import BANK
from test_pach_opinion_challenge import CASES
from test_pach_counterexample import CLAIMS

class ClaimStructureTests(unittest.TestCase):
    claims=["The patron was the first to notice the event.",
            "The subsequent test returned an opposite outcome.",
            "The assistant discovered a flaw in the instrument.",
            "A second independent witness measured matching readings.",
            "He refused the invitation and kept his quarters.",
            "The instrument was carried to the upper room intact."]
    def test_composed_claims(self):
        for (topic,_,objection),claim in zip(CASES,self.claims):
            v=ClaimStructureVisit(Individual(),"v")
            for s in ["What do you think of "+BANK[topic].topic+"?","Why?",objection,"What would convince you?"]:v.turn(s)
            reply,t=v.turn(claim)
            self.assertEqual(t["route"],"structured_claim")
            self.assertEqual(reply,structured_claim(claim,topic))
            self.assertEqual(t["claim_source"],"visitor_statement")
            self.assertEqual(t["calls"],0)
            for key in ("verified_fact","assent_inferred","commitment_created","durable_preference"):self.assertFalse(t[key])
            self.assertNotEqual(v.turn(claim)[1]["route"],"structured_claim")
    def test_no_context(self):
        for (topic,_,_),claim in zip(CASES,self.claims):
            self.assertNotEqual(ClaimStructureVisit(Individual(),"v").turn(claim)[1]["route"],"structured_claim")
            for variant in ['"'+claim+'"',claim[:-1]+"?","Perhaps "+claim.lower(),claim+" I doubt it.",claim+"; or so he claimed"]:
                self.assertIsNone(structured_claim(variant,topic))
    def test_preserves_prior(self):
        for (topic,_,objection),claim in zip(CASES,CLAIMS):
            visits=[CounterexampleVisit(Individual(),"v"),ClaimStructureVisit(Individual(),"v")]
            for s in ["What do you think of "+BANK[topic].topic+"?","Why?",objection,"What would convince you?",claim]:
                a,b=[v.turn(s) for v in visits]
                self.assertEqual(a[0],b[0])
                self.assertEqual(a[1]["route"],b[1]["route"])
if __name__=="__main__":unittest.main()
