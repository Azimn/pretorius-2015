import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_public_thread import GARDEN, GARDEN_RESTATEMENT, GARDEN_EVIDENCE

class TerminalEvidenceRestatement(unittest.TestCase):
    prefix=("You should be an excellent gardener.","What became of the plant?","Actually, I meant the explanation.","What made you change your mind?")
    def prepared(self):
        v=RecollectionVisit(Individual(),"Guest")
        for q in self.prefix:
            response,trace=v.turn(q)
        self.assertEqual(response,GARDEN_EVIDENCE.speech)
        self.assertIn(GARDEN,v.graphs.closed)
        self.assertIsNone(v.graphs.active)
        return v
    def test_restatement_once_on_same_source(self):
        for q in (self.prefix[-1],"What evidence changed your mind?","Why did you reconsider?"):
            with self.subTest(q=q):
                v=self.prepared()
                text,tr=v.turn(q)
                self.assertEqual(text,GARDEN_RESTATEMENT)
                self.assertEqual(tr["thread_act"],"terminal_restatement")
                self.assertEqual(tr["calls"],0)
                self.assertEqual(v.history[-1],(q,text))
                self.assertIsNone(v.graphs.active)
                self.assertIsNone(v.public_thread)
                self.assertIn(GARDEN,v.graphs.closed)
                self.assertNotIn(GARDEN,[b.graph for b in v.graphs.suspended])
                self.assertNotEqual(v.turn(q)[0],GARDEN_RESTATEMENT)
    def test_quote_compound_and_hypothesis(self):
        for q in ('"What made you change your mind?"',self.prefix[-1]+" Where is Paris?","If Clara was mistaken, what changed your mind?"):
            with self.subTest(q=q):
                self.assertNotEqual(self.prepared().turn(q)[0],GARDEN_RESTATEMENT)
    def test_source_boundary(self):
        for mode in ("release","boundary","other","wrong_previous","withheld","new_topic","off"):
            with self.subTest(mode=mode):
                v=self.prepared()
                if mode=="release":v.turn("Never mind.")
                elif mode=="boundary":v.turn("Please no more questions tonight.")
                elif mode=="other":v=RecollectionVisit(Individual(),"Other")
                elif mode=="wrong_previous":v.history[-1]=(self.prefix[-1],"Not the evidence.")
                elif mode=="withheld":v.graphs.withheld.add(GARDEN)
                elif mode=="new_topic":v.turn("Do you have a favorite author?")
                elif mode=="off":v.public_thread_continuity=False
                self.assertNotEqual(v.turn(self.prefix[-1])[0],GARDEN_RESTATEMENT)
if __name__=="__main__":unittest.main()
