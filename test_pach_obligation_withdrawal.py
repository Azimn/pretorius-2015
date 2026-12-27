import unittest
from pach import Individual
from pach_obligation_withdrawal import ObligationWithdrawalVisit,opening,follow,Withdrawal
from pach_social_obligation import Frame
OPEN="My colleague asked me to attend a reception, but I feel obliged to go."
class WithdrawalTests(unittest.TestCase):
    def setUp(self): self.v=ObligationWithdrawalVisit(Individual(),"visitor")
    def accepted(self):
        self.v.turn(OPEN);self.v.turn("I promised to go.")
    def check(self,q,response,kind):
        reply,t=self.v.turn(q)
        self.assertEqual((t["route"],t["calls"],t["host_response"],t["answer_kind"]),("obligation_withdrawal",0,response,kind))
        self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
        return reply
    def test_ack_is_not_agreement(self):
        self.accepted();self.check("I have withdrawn my acceptance.","unknown","withdrawal")
        self.assertIn("not consent",self.check("My host has acknowledged my message.","acknowledged","host_acknowledged"))
        self.assertIn("another question",self.check("Am I still expected to attend?","acknowledged","judgment"))
    def test_agreement_and_objection(self):
        for q,state in (("My host accepted my withdrawal.","agreed"),("My host objects to my withdrawal.","objected")):
            self.accepted();self.check("I have told my host I cannot attend.","unknown","notice")
            self.check(q,state,"host_"+state);self.check("Am I still expected to attend?",state,"judgment")
    def test_silence_and_intent(self):
        self.accepted();t=self.v.turn("I intend to withdraw my acceptance.")[1]
        self.assertEqual(t["promise_status"],"accepted")
        self.check("I withdrew my acceptance.","unknown","withdrawal")
        self.check("My host has not answered yet.","unanswered","host_unanswered")
        self.assertIn("cannot tell",self.check("Should I go after all?","unanswered","judgment"))
    def test_scope(self):
        for event in ("tea","dinner","supper","a lecture","a recital","a concert","a reception"):
            self.assertEqual(opening(Frame(event,"accepted"),"I have withdrawn my acceptance of the invitation to "+event+".")[0].event,event)
        self.assertIsNone(opening(Frame("tea","accepted"),"I have withdrawn my acceptance of the invitation to supper."))
        self.assertIsNone(opening(Frame("tea","unaccepted"),"I withdrew my acceptance."))
    def test_no_stale_or_cross_visitor(self):
        self.accepted();self.check("I withdrew my acceptance.","unknown","withdrawal")
        other=ObligationWithdrawalVisit(Individual(),"other")
        self.assertNotEqual(other.turn("My host accepted my withdrawal.")[1]["route"],"obligation_withdrawal")
        self.v.history[-1]=("I withdrew my acceptance.","not delivered")
        self.assertNotEqual(self.v.turn("My host accepted my withdrawal.")[1]["route"],"obligation_withdrawal")
    def test_negative(self):
        for q in ('She said, "I withdrew my acceptance."',"If I withdrew my acceptance.","I withdrew my acceptance. What is your favourite colour?","I intend to withdraw my acceptance.","My host accepted my withdrawal."):
            self.accepted();self.assertNotEqual(self.v.turn(q)[1]["route"],"obligation_withdrawal")
    def test_pivot(self):
        self.accepted();self.check("I withdrew my acceptance.","unknown","withdrawal")
        self.v.turn("What is your favourite colour?")
        self.assertNotEqual(self.v.turn("My host accepted my withdrawal.")[1]["route"],"obligation_withdrawal")
    def test_current_host_response_distinct(self):
        f=Withdrawal("tea","told","acknowledged")
        self.assertIsNone(follow(f,"My neighbour accepted her withdrawal."))
        self.assertEqual(follow(f,"My host has agreed to my withdrawal.")[0].response,"agreed")
    def test_repeated_notice_does_not_erase_reply(self):
        f=Withdrawal("tea","told","agreed")
        self.assertEqual(follow(f,"I have told my host I cannot attend.")[0],f)
        self.assertEqual(follow(Withdrawal("tea","reported"),"My host has not answered yet.")[0].notice,"reported")
if __name__=="__main__":unittest.main()
