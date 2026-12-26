import unittest
from pach import Individual
from pach_concert import ConcertVisit
from pach_flattering_letter import FlatteringLetterVisit
O="I heard a violinist last evening who played beautifully until the last piece. Then everything went to pieces."
D="A string broke. He went on playing, though the audience began to laugh."
A="Some laughed, others applauded him for finishing. I thought the applause a little patronizing."
J="He finished the piece. I cannot decide whether I admired his persistence or wished he would stop."
C="I thought the audience behaved rather badly, actually."
E="I shall think about that next time I attend a concert."
class ConcertTests(unittest.TestCase):
    def setUp(self): self.v=ConcertVisit(Individual(),"a")
    def check(self,q,stage):
        r,t=self.v.turn(q)
        self.assertEqual(t["route"],"concert")
        self.assertEqual(t["answer_kind"],stage)
        self.assertFalse(t["verified_fact"])
        self.assertFalse(t["commitment_created"])
        self.assertEqual(t["calls"],0)
    def test_full(self):
        for q,s in zip([O,D,A,J,C,E],["opening","detail","audience","judgment","challenge","close"]): self.check(q,s)
        self.assertNotEqual(self.v.turn(E)[1]["route"],"concert")
    def test_short(self):
        self.check(O,"opening");self.check(J,"judgment");self.check(E,"close")
    def test_isolation(self):
        self.check(O,"opening")
        self.assertNotEqual(ConcertVisit(Individual(),"b").turn(D)[1]["route"],"concert")
        self.v.history[-1]=(O,"Another reply")
        self.assertNotEqual(self.v.turn(D)[1]["route"],"concert")
    def test_pivot(self):
        self.check(O,"opening"); self.v.turn("What is your favourite colour?")
        self.assertNotEqual(self.v.turn(D)[1]["route"],"concert")
    def test_negative(self):
        for q in [D,J,'She said, "'+O+'"','If '+O,O+' What is your favourite colour?','I did not hear a violinist last evening.']:
            self.assertNotEqual(self.v.turn(q)[1]["route"],"concert")
    def test_prior(self):
        b=FlatteringLetterVisit(Individual(),"a")
        for q in ["Good evening.","What is your favourite colour?","Why?","Good night."]:
            r,t=b.turn(q);s,u=self.v.turn(q);self.assertEqual((r,t["route"]),(s,u["route"]))
