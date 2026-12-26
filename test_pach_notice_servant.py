import unittest
from pach import Individual
from pach_notice_servant import NoticeServantVisit
from test_pach_notice_correction import OPEN,SENT,AGREED,QUESTION
class ServantTest(unittest.TestCase):
    def start(self):
        v=NoticeServantVisit(Individual(),"visitor")
        for q in (OPEN,"I promised to go.",SENT,AGREED,"It turns out my letter never arrived."):v.turn(q)
        return v
    def test_commission_content_separate(self):
        for clause,response in (("", "unknown"),(" that I need not come","agreed"),(" that I must attend","objected")):
            v=self.start();t=v.turn("My host sent word through a servant"+clause+".")[1]
            self.assertEqual((t["commission"],t["reported_response"],t["host_response"],t["letter_receipt"]),("visitor_attributed",response,"unknown","not_arrived"))
            self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
            self.assertEqual(v.turn(QUESTION)[1]["host_response"],"unknown")
    def test_bare_authority(self):
        v=self.start();t=v.turn("A servant told me I need not come.")[1]
        self.assertEqual(t["commission"],"unknown")
        t=v.turn("The servant says my host sent him to excuse me.")[1]
        self.assertEqual((t["commission"],t["host_response"]),("servant_attributed","unknown"))
    def test_doubt_and_resolution(self):
        v=self.start();v.turn("My host sent word through a servant that I need not come.")
        self.assertEqual(v.turn("I am not sure my host sent the servant.")[1]["commission"],"uncertain")
        t=v.turn("My host has now told me directly that I must attend.")[1]
        self.assertEqual((t["host_response"],t["letter_receipt"]),("objected","not_arrived"))
    def test_expired_guards(self):
        for q in ("If my host sent word through a servant.",'"My host sent word through a servant."',"My sister sent word through a servant.","My host did not send word through a servant.","My host sent word through a servant. Cancel it."):
            v=self.start();self.assertNotEqual(v.turn(q)[1]["route"],"notice_servant")
            self.assertNotEqual(v.turn("My host sent word through a servant.")[1]["route"],"notice_servant")
