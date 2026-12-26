import unittest
from pach import Individual
from pach_kindness import KindnessVisit
from pach_supper import SupperVisit
O="A gentleman gave money to an old acquaintance and subsequently made certain that everybody heard about it."
A="It was a small sum, but it made a real difference to the recipient."
B="He wanted to be admired. The recipient knew perfectly well why he had done it."
R="The acquaintance was grateful, though rather embarrassed by the attention."
J="I don't think a selfish motive entirely spoils a useful act."
Z="It is an awkward business, judging other people's motives."
class KindnessTests(unittest.TestCase):
    def setUp(self): self.v=KindnessVisit(Individual(),"a")
    def check(self,q,stage):
        r,t=self.v.turn(q)
        self.assertEqual((t["route"],t["answer_kind"],t["calls"]),("kindness",stage,0))
        self.assertFalse(t["verified_fact"]); self.assertFalse(t["commitment_created"])
        return r
    def test_full(self):
        for q,s in zip([O,A,B,R,J,Z],["opening","benefit","motive","effect","challenge","close"]): self.check(q,s)
        self.assertNotEqual(self.v.turn(J)[1]["route"],"kindness")
    def test_short(self):
        self.check(O,"opening");self.check(J,"challenge");self.check(Z,"close")
    def test_scope(self):
        self.check(O,"opening");self.v.turn("What is your favourite colour?")
        self.assertNotEqual(self.v.turn(A)[1]["route"],"kindness")
        self.check(O,"opening");self.v.history[-1]=(O,"Undelivered.")
        self.assertNotEqual(self.v.turn(A)[1]["route"],"kindness")
        self.check(O,"opening")
        self.assertNotEqual(KindnessVisit(Individual(),"b").turn(A)[1]["route"],"kindness")
    def test_negative(self):
        for q in (A,B,R,J,Z,'She said, "'+O+'"','If '+O,O+' What is your favourite colour?'):
            self.assertNotEqual(self.v.turn(q)[1]["route"],"kindness")
    def test_reopen(self):
        self.check(O,"opening");self.check(O,"opening");self.check(A,"benefit")
    def test_prior(self):
        b=SupperVisit(Individual(),"a")
        for q in ("Good evening.","What is your favourite colour?","Why?","Good night."):
            r,t=b.turn(q);s,u=self.v.turn(q);self.assertEqual((r,t["route"]),(s,u["route"]))
