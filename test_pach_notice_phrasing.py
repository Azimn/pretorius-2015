import unittest
from pach import Individual
from pach_notice_phrasing import NoticePhrasingVisit,notice_open,notice_follow
from pach_obligation_withdrawal import Withdrawal
from pach_social_obligation import Frame
OPEN="My colleague asked me to attend a reception, but I feel obliged to go."
SENT="I sent word that I must cancel."
class NoticeTests(unittest.TestCase):
    def fresh(self,accepted=True):
        v=NoticePhrasingVisit(Individual(),"visitor")
        v.turn(OPEN);v.turn("I promised to go." if accepted else "I haven't promised anything.")
        return v
    def test_sent_is_not_receipt(self):
        v=self.fresh();r,t=v.turn(SENT)
        self.assertEqual((t["withdrawal_notice"],t["host_response"]),("sent","unknown"))
        self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
        self.assertIn("no guarantee",v.turn("Has my host received it?")[0])
    def test_reported_is_not_notice(self):
        v=self.fresh();r,t=v.turn("I have cancelled my engagement.")
        self.assertEqual(t["withdrawal_notice"],"reported")
        self.assertIn("not informing",v.turn("Have I told my host?")[0])
    def test_received_not_agreed(self):
        v=self.fresh();v.turn(SENT)
        self.assertEqual(v.turn("My host received my note.")[1]["host_response"],"acknowledged")
        self.assertIn("another question",v.turn("Am I still expected to attend?")[0])
    def test_agreed_and_objected(self):
        for raw,state in [("My host says I need not come.","agreed"),("My host insists that I come.","objected")]:
            v=self.fresh();v.turn(SENT)
            self.assertEqual(v.turn(raw)[1]["host_response"],state)
            self.assertEqual(v.turn("Am I still expected to attend?")[1]["host_response"],state)
    def test_no_stale_or_unaccepted(self):
        self.assertNotEqual(self.fresh(False).turn(SENT)[1]["route"],"notice_phrasing")
        v=self.fresh();v.turn(SENT);v.turn("What is your favourite colour?")
        self.assertNotEqual(v.turn("My host received my note.")[1]["route"],"notice_phrasing")
    def test_complete_statement_only(self):
        for q in ["If I sent word that I must cancel.","I have not sent word that I must cancel.","I shall send word that I must cancel.",'She said, "I sent word that I must cancel."',SENT+" Why?"]:
            self.assertIsNone(notice_open(Frame("tea","accepted"),q))
            self.assertNotEqual(self.fresh().turn(q)[1]["route"],"notice_phrasing")
    def test_repeat_keeps_ack(self):
        f=Withdrawal("tea","told","acknowledged")
        self.assertEqual(notice_follow(f,SENT)[0],f)
    def test_binding_and_cross_visitor(self):
        v=self.fresh();v.turn(SENT);v.history[-1]=("different","unseen")
        self.assertNotEqual(v.turn("My host received my note.")[1]["route"],"notice_phrasing")
        self.assertNotEqual(NoticePhrasingVisit(Individual(),"another").turn("My host received my note.")[1]["route"],"notice_phrasing")
if __name__=="__main__":unittest.main()
