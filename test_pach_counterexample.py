import unittest
from pach import Individual
from pach_counterexample import CounterexampleVisit, counterexample, COUNTERS
from pach_challenge_evidence import PROOFS
from pach_opinions500 import BANK
from test_pach_opinion_challenge import CASES
CLAIMS=[
"The sponsor made the decisive observation himself.",
"The second trial gave the opposite result.",
"The apprentice found a crack in the vessel.",
"A second observer obtained the same result.",
"He refused and kept his lodging.",
"The instrument reached the top undamaged.",
]
class CounterexampleTests(unittest.TestCase):
    def make(self,topic,objection,ask=None):
        v=CounterexampleVisit(Individual(),"v")
        v.turn("What do you think of "+BANK[topic].topic+"?")
        v.turn("Why?")
        v.turn(objection)
        if ask:self.assertEqual(v.turn(ask)[1]["route"],"challenge_evidence")
        return v

    def test_actual_delivery(self):
        for (topic,_,objection),claim in zip(CASES,CLAIMS):
            for ask,idx in (("What would convince you?",0),("Can you give me a concrete example?",1)):
                v=self.make(topic,objection,ask)
                reply,t=v.turn(claim)
                self.assertEqual((reply,t["route"]),(COUNTERS[topic][1],"counterexample"))
                self.assertEqual(t["basis_reply"],PROOFS[topic][idx])
                self.assertEqual(t["claim_source"],"visitor_statement")
                for k in ("verified_fact","durable_preference","commitment_created","assent_inferred"):
                    self.assertFalse(t[k])
                self.assertEqual(t["calls"],0)
                self.assertEqual(v.history[-1],(claim,reply))
                self.assertNotEqual(v.turn(claim)[1]["route"],"counterexample")

    def test_expired_and_no_delivery(self):
        for (topic,_,objection),claim in zip(CASES,CLAIMS):
            for pivot in (None,"Never mind.","What do you think of gin before breakfast?"):
                v=self.make(topic,objection,"What would convince you?" if pivot else None)
                if pivot:v.turn(pivot)
                self.assertNotEqual(v.turn(claim)[1]["route"],"counterexample")
            self.assertNotEqual(CounterexampleVisit(Individual(),"another").turn(claim)[1]["route"],"counterexample")

    def test_guard(self):
        for i,((topic,_,_),claim) in enumerate(zip(CASES,CLAIMS)):
            for raw in ('"'+claim+'"',claim[:-1]+"?",claim+" What about supper?","I doubt that "+claim[0].lower()+claim[1:],CLAIMS[(i+1)%6]):
                self.assertIsNone(counterexample(raw,topic))
if __name__=="__main__":unittest.main()
