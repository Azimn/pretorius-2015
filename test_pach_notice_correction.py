import unittest
from pach import Individual
from pach_notice_correction import NoticeCorrectionVisit,correction
from pach_obligation_withdrawal import Withdrawal
from pach_notice_phrasing import NoticePhrasingVisit
OPEN="My colleague asked me to attend a reception, but I feel obliged to go."
SENT="I sent word that I must cancel."
ACK="My host received my note."
AGREED="My host says I need not come."
OBJ="My host insists that I come."
QUESTION="Am I still expected to attend?"
WRONG="I sent the note to the wrong person."
class CorrectionTests(unittest.TestCase):
    def fresh(self,status=ACK):
        v=NoticeCorrectionVisit(Individual(),"visitor")
        for q in (OPEN,"I promised to go.",SENT,status):v.turn(q)
        return v
    def test_receipt_retraction(self):
        v=self.fresh()
        r,t=v.turn("I was mistaken; my host has not received my note.")
        self.assertEqual((t["withdrawal_notice"],t["host_response"]),("sent","unknown"))
        self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
        self.assertIn("not established",v.turn("Has my host received it?")[0])
        self.assertEqual(v.turn(QUESTION)[1]["host_response"],"unknown")
    def test_wrong_recipient(self):
        v=self.fresh()
        self.assertEqual(v.turn(WRONG)[1]["withdrawal_notice"],"reported")
        self.assertIn("not informing",v.turn("Have I told my host?")[0])
    def test_reverse_and_downgrade(self):
        for start,q,state in [
           (AGREED,"My host has changed his mind and insists that I come.","objected"),
           (OBJ,"I was mistaken; my host has agreed to release me.","agreed"),
           (AGREED,"I misunderstood; my host only acknowledged my note.","acknowledged"),
           (AGREED,"I am not sure my host agreed after all.","unknown")]:
            v=self.fresh(start)
            self.assertEqual(v.turn(q)[1]["host_response"],state)
            self.assertEqual(v.turn(QUESTION)[1]["host_response"],state)
    def test_dispatch_retracted(self):
        v=self.fresh(AGREED)
        self.assertEqual(v.turn("I was mistaken; I never sent the note.")[1]["host_response"],"unknown")
        self.assertEqual(v.turn(QUESTION)[1]["host_response"],"unknown")
    def test_unsupported_stage(self):
        self.assertIsNone(correction(Withdrawal("tea","sent"),"I misunderstood; my host only acknowledged my note."))
        self.assertIsNone(correction(Withdrawal("tea","sent"),"I was mistaken; my host has not received my note."))
    def test_letter_written_not_sent(self):
        v=NoticeCorrectionVisit(Individual(),"visitor")
        v.turn(OPEN);v.turn("I promised to go.")
        self.assertEqual(v.turn("I have written a letter withdrawing from the engagement.")[1]["withdrawal_notice"],"reported")
        self.assertIn("not informing",v.turn("Have I told my host?")[0])
    def test_stale_and_cross_visitor(self):
        v=self.fresh(); v.turn("What is your favourite colour?")
        self.assertNotEqual(v.turn(WRONG)[1]["route"],"notice_correction")
        self.assertNotEqual(NoticeCorrectionVisit(Individual(),"another").turn(WRONG)[1]["route"],"notice_correction")
    def test_adverse(self):
        for q in ['If '+WRONG, 'She said, "'+WRONG+'"',WRONG+' Please cancel it for me.',"My sister sent the note to the wrong person."]:
            self.assertNotEqual(self.fresh().turn(q)[1]["route"],"notice_correction")
if __name__=="__main__":unittest.main()
