import unittest
from pach import Individual
from pach_unified import RecollectionVisit


class ReconciledTests(unittest.TestCase):
    def test_wilde(self):
        for question in ("Do you think he deserves it?", "Does he deserve that?"):
            brain = Individual()
            v = RecollectionVisit(brain, "A")
            for phrase in ("Could you recommend a play?", "Why is that?", "Could you tell me more?"):
                v.turn(phrase)
            self.assertNotIn("dividend", RecollectionVisit(brain, "B").turn(question)[0])
            reply, trace = v.turn(question)
            self.assertIn("Exposure", reply)
            self.assertIn("Blackmail", reply)
            self.assertEqual(trace["calls"], 0)
            self.assertIn("confession", v.turn("What should he have done instead?")[0])
            v.turn("Do you like cats?")
            self.assertNotIn("dividend", v.turn(question)[0])

    def test_document(self):
        for reason, verdict in (("It is a copy of my account.", "second observation"),
                                ("It records an earlier trial.", "earlier trial")):
            v = RecollectionVisit(Individual(), "Guest")
            v.turn("The needle moved.")
            v.turn("My notebook records that the needle moved.")
            v.turn(reason)
            reply, trace = v.turn("Does that prove it?")
            self.assertIn(verdict, reply)
            self.assertFalse(trace["document_inspected"])
            self.assertFalse(trace["verified_fact"])
            self.assertEqual(v.history[-1][1], reply)
