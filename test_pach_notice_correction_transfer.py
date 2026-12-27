import unittest
from pach import Individual
from pach_notice_correction_transfer import NoticeCorrectionTransferVisit,transfer
from pach_obligation_withdrawal import Withdrawal
from test_pach_notice_correction import OPEN,SENT,ACK,AGREED,OBJ,QUESTION

class TransferTests(unittest.TestCase):
    def visit(self,status):
        v=NoticeCorrectionTransferVisit(Individual(),"visitor")
        for q in (OPEN,"I promised to go.",SENT,status):v.turn(q)
        return v
    def test_arrival_retraction(self):
        v=self.visit(ACK)
        r,t=v.turn("It turns out my letter never arrived.")
        self.assertEqual((t["answer_kind"],t["host_response"]),("receipt_retracted","unknown"))
        self.assertEqual(v.turn("Has my host received it?")[1]["host_response"],"unknown")
    def test_consent_conflict(self):
        for status in (AGREED,OBJ):
            v=self.visit(status)
            r,t=v.turn("Apparently my host did not receive the note.")
            self.assertIn("reported an answer",r)
            self.assertEqual((t["answer_kind"],t["host_response"]),("receipt_consent_conflict","unknown"))
            self.assertFalse(t["commitment_created"])
            self.assertFalse(t["verified_fact"])
            self.assertEqual(v.turn(QUESTION)[1]["host_response"],"unknown")
            self.assertTrue(any(q==status for q,_ in v.history))
    def test_reversal_is_distinct(self):
        v=self.visit(AGREED)
        self.assertEqual(v.turn("My host now insists that I come.")[1]["host_response"],"objected")
    def test_no_state_invention(self):
        for frame in (Withdrawal("tea","sent"),Withdrawal("tea","reported")):
            self.assertIsNone(transfer(frame,"It turns out my letter never arrived."))
            self.assertIsNone(transfer(frame,"My host merely acknowledged my letter."))
    def test_adverse(self):
        for raw in ("If it turns out my letter never arrived.","It turns out my sister's letter never arrived.",
                    "It turns out my letter never arrived. Cancel it.","She said, \"It turns out my letter never arrived.\"",
                    "It turns out my invitation never arrived."):
            self.assertNotEqual(self.visit(ACK).turn(raw)[1]["route"],"notice_correction_transfer")
    def test_expired(self):
        v=self.visit(ACK);v.turn("What is your favourite colour?")
        self.assertNotEqual(v.turn("It turns out my letter never arrived.")[1]["route"],"notice_correction_transfer")
if __name__=="__main__":unittest.main()
