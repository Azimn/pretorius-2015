import re, unittest
from pach import Individual
from pach_supper import SupperVisit,select_edge
from pach_concert import ConcertVisit
O="Our hostess at supper last night forbade any discussion of politics. Naturally it was the only thing anyone wanted to discuss."
D="She was quite serious. We had been arguing over the soup."
I="The argument was about a local election, not about anything that could be settled at dinner."
A="Nobody wanted to quarrel with her, so we spent the next half hour discussing the weather."
J="I rather think she was entitled to a peaceful evening."
Z="At any rate the pudding was excellent."
class SupperTests(unittest.TestCase):
    def setUp(self): self.v=SupperVisit(Individual(),"a")
    def check(self,q,stage):
        r,t=self.v.turn(q)
        self.assertEqual((t["route"],t["answer_kind"],t["calls"]),("supper",stage,0))
        self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
        return r
    def test_full(self):
        for q,s in zip([O,D,I,A,J,Z],["opening","detail","issue","answer","challenge","close"]): self.check(q,s)
        self.assertNotEqual(self.v.turn(Z)[1]["route"],"supper")
    def test_short(self):
        self.check(O,"opening");self.check(J,"challenge");self.check(Z,"close")
    def test_pivot_and_corruption(self):
        self.check(O,"opening");self.v.turn("What is your favourite colour?")
        self.assertNotEqual(self.v.turn(D)[1]["route"],"supper")
        self.check(O,"opening");self.v.history[-1]=(O,"Not delivered")
        self.assertNotEqual(self.v.turn(D)[1]["route"],"supper")
        self.check(O,"opening")
        self.assertNotEqual(SupperVisit(Individual(),"b").turn(D)[1]["route"],"supper")
    def test_reopen(self):
        self.check(O,"opening");self.check(O.replace("forbade","prohibited"),"opening");self.check(D,"detail")
    def test_negative(self):
        for q in (D,I,A,J,Z,'She said, "'+O+'"','If '+O,O+' What is your favourite colour?'):
            self.assertNotEqual(self.v.turn(q)[1]["route"],"supper")
    def test_ambiguous_edge(self):
        r=((None,),"a",re.compile("x"),"one")
        self.assertIsNone(select_edge((r,r),None,"x"))
        self.assertIsNone(select_edge((r,),"a","x"))
        self.assertIsNone(select_edge((r,),None,"xx"))
    def test_prior(self):
        b=ConcertVisit(Individual(),"a")
        for q in ("Good evening.","What is your favourite colour?","Why?","Good night."):
            r,t=b.turn(q);s,u=self.v.turn(q);self.assertEqual((r,t["route"]),(s,u["route"]))
