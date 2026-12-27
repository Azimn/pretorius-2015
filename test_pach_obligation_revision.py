import unittest
from pach import Individual
from pach_obligation_revision import ObligationRevisionVisit,revision
from pach_social_obligation import Frame
OPEN="A colleague has invited me to a lecture, but I feel obliged to accept."
class RevisionTests(unittest.TestCase):
    def setUp(self):self.v=ObligationRevisionVisit(Individual(),"visitor")
    def accepted(self):
        self.v.turn(OPEN);self.v.turn("I promised to go.")
    def assert_revision(self,q,status,stage):
        reply,t=self.v.turn(q)
        self.assertEqual((t["route"],t["calls"],t["promise_status"],t["answer_kind"]),("obligation_revision",0,status,stage))
        self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
        return reply
    def test_reverse_both_directions(self):
        self.accepted()
        self.assert_revision("Actually, I have not accepted yet.","unaccepted","revised")
        self.assertIn("Not in the least",self.v.turn("Would it be rude to refuse?")[0])
        self.assert_revision("I was mistaken. I have accepted the invitation to a lecture.","accepted","revised")
        self.assertIn("After accepting",self.v.turn("Would it be rude to refuse?")[0])
    def test_confirmation_not_new_commitment(self):
        self.accepted()
        self.assert_revision("Correction: I had already accepted.","accepted","confirmed")
    def test_intention_does_not_cancel(self):
        self.accepted()
        self.assert_revision("I intend to withdraw my acceptance.","accepted","intention")
        self.assertIn("After accepting",self.v.turn("Would it be rude to refuse?")[0])
    def test_matched_scope(self):
        self.accepted()
        self.assert_revision("I misspoke. I haven't accepted the invitation to a lecture.","unaccepted","revised")
    def test_wrong_scope_and_compound(self):
        for q in ("Actually, I haven't accepted the invitation to tea.",
                  "Actually, I haven't accepted yet. What is your favourite colour?",
                  '"Actually, I have not accepted yet."',"If I have not accepted yet.",
                  "Actually, I have promised anything."):
            self.accepted()
            self.assertNotEqual(self.v.turn(q)[1]["route"],"obligation_revision")
    def test_binding_and_closure(self):
        self.accepted();self.v.history[-1]=("I promised to go.","Different delivery.")
        self.assertNotEqual(self.v.turn("Actually, I have not accepted yet.")[1]["route"],"obligation_revision")
        self.accepted();self.v.turn("I think I shall decline.")
        self.assertNotEqual(self.v.turn("Actually, I have not accepted yet.")[1]["route"],"obligation_revision")
    def test_scope_generic(self):
        for event in ("tea","dinner","supper","a lecture","a recital","a concert","a reception"):
            out=revision(Frame(event,"accepted"),"I was mistaken. I had not accepted the invitation to "+event+".")
            self.assertEqual(out[0],Frame(event,"unaccepted"))
    def test_unrelated_visitor(self):
        self.accepted()
        other=ObligationRevisionVisit(Individual(),"other")
        self.assertNotEqual(other.turn("Actually, I have not accepted yet.")[1]["route"],"obligation_revision")
if __name__=="__main__":unittest.main()
