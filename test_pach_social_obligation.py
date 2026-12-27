import unittest
from pach import Individual
from pach_social_obligation import SocialObligationVisit, Frame, respond
from pach_kindness import KindnessVisit

OPEN="A colleague has invited me to a lecture, but I feel obliged to accept."
class SocialObligationTests(unittest.TestCase):
    def setUp(self): self.v=SocialObligationVisit(Individual(),"a")
    def check(self,q,stage):
        r,t=self.v.turn(q)
        self.assertEqual((t["route"],t["answer_kind"],t["calls"]),("social_obligation",stage,0))
        self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
        return r
    def test_promise_distinction(self):
        self.check(OPEN,"opening");self.check("I have already promised to attend.","accepted")
        self.assertIn("After accepting",self.check("Would it be rude to refuse?","judgment"))
        self.check(OPEN,"opening");self.check("I have not accepted yet.","unaccepted")
        self.assertIn("Not in the least",self.check("Would it be rude to refuse?","judgment"))
    def test_unknown(self):
        self.check(OPEN,"opening");self.assertIn("depends",self.check("Would it be rude to refuse?","judgment"))
    def test_preserve_habit_and_bind(self):
        q="My cousin invited me to tea, but I feel obliged to go."
        b=KindnessVisit(Individual(),"a")
        r,t=b.turn(q);s,u=self.v.turn(q)
        self.assertEqual((r,t["route"]),(s,u["route"]))
        self.check("I would rather stay at home.","preference")
        self.check("Would a shorter visit be enough?","alternative")
    def test_interruption(self):
        self.check(OPEN,"opening");self.v.turn("What is your favourite colour?")
        self.assertNotEqual(self.v.turn("Would it be rude to refuse?")[1]["route"],"social_obligation")
        self.check(OPEN,"opening");self.v.history[-1]=(OPEN,"Undelivered.")
        self.assertNotEqual(self.v.turn("Would it be rude to refuse?")[1]["route"],"social_obligation")
    def test_negative(self):
        for q in ('She said, "'+OPEN+'"',"If "+OPEN,OPEN+" What is your favourite colour?",
                  "A colleague has invited me to a lecture, but I do not feel obliged to accept.",
                  "Would it be rude to refuse?"):
            self.assertNotEqual(self.v.turn(q)[1]["route"],"social_obligation")
    def test_closure(self):
        self.check(OPEN,"opening");self.check("I think I shall decline.","close")
        self.assertNotEqual(self.v.turn("Would it be rude to refuse?")[1]["route"],"social_obligation")
    def test_reopen_resets(self):
        self.check(OPEN,"opening");self.check("I have already promised to attend.","accepted")
        self.check("My neighbor asked me to attend a concert, but I feel obliged to go.","opening")
        self.assertIn("depends",self.check("Would it be rude to refuse?","judgment"))
    def test_cross_visitor(self):
        self.check(OPEN,"opening")
        self.assertNotEqual(SocialObligationVisit(Individual(),"b").turn("Would it be rude to refuse?")[1]["route"],"social_obligation")
