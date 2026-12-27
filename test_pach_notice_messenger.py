import unittest
from pach import Individual
from pach_notice_messenger import NoticeMessengerVisit
from test_pach_notice_correction import OPEN,SENT,AGREED,OBJ,QUESTION

class MessengerTest(unittest.TestCase):
    def start(self,status=AGREED):
        v=NoticeMessengerVisit(Individual(),"visitor")
        for q in (OPEN,"I promised to go.",SENT,status,"It turns out my letter never arrived."):v.turn(q)
        return v
    def test_indirect_not_consent(self):
        for status,source,expected in [(AGREED,"A messenger told me my host said I need not come.","agreed"),(OBJ,"A messenger told me my host insisted I attend.","objected"),(AGREED,"A messenger told me I need not come.","unknown")]:
            v=self.start(status); t=v.turn(source)[1]
            self.assertEqual((t["reported_response"],t["host_response"],t["letter_receipt"]),(expected,"unknown","not_arrived"))
            self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
            self.assertEqual(v.turn(QUESTION)[1]["host_response"],"unknown")
    def test_direct_confirmation(self):
        v=self.start();v.turn("A messenger told me my host said I need not come.")
        t=v.turn("My host has now told me directly that I must attend.")[1]
        self.assertEqual((t["host_response"],t["letter_receipt"]),("objected","not_arrived"))
        self.assertEqual(v.turn(QUESTION)[1]["host_response"],"objected")
    def test_receipt_is_separate(self):
        for q,expected in [("My host has now told me the letter arrived.","reported_arrived"),("A messenger says the letter arrived, but my host says it did not.","conflicting")]:
            v=self.start();v.turn("A messenger told me my host said I need not come.")
            t=v.turn(q)[1];self.assertEqual((t["letter_receipt"],t["host_response"]),(expected,"unknown"))
            self.assertEqual(v.turn("Has my host received it?")[1]["letter_receipt"],expected)
            self.assertEqual(v.turn(QUESTION)[1]["host_response"],"unknown")
    def test_relay_corrections(self):
        v=self.start();v.turn("A messenger told me my host said I need not come.")
        t=v.turn("The messenger says my host now insists I come.")[1]
        self.assertEqual((t["reported_response"],t["host_response"]),("objected","unknown"))
        self.assertEqual(v.turn("I am not certain the messenger heard my host correctly.")[1]["reported_response"],"unknown")
    def test_face_to_face(self):
        v=self.start(OBJ);t=v.turn("My host told me face to face.")[1]
        self.assertEqual((t["host_response"],t["response_channel"]),("objected","in_person"))
    def test_expiry_and_negative(self):
        command="A messenger told me my host said I need not come."
        for q in ("If "+command, 'She said, "'+command+'"', command+" Cancel it.", "A messenger told my sister her host said she need not come.","What is your favourite colour?"):
            v=self.start(); self.assertNotEqual(v.turn(q)[1]["route"],"notice_messenger")
            self.assertNotEqual(v.turn(command)[1]["route"],"notice_messenger")
        self.assertNotEqual(NoticeMessengerVisit(Individual(),"other").turn(command)[1]["route"],"notice_messenger")
    def test_no_action(self):
        v=self.start();v.turn("A messenger told me my host said I need not come.")
        self.assertNotEqual(v.turn("Cancel my engagement.")[1]["route"],"notice_messenger")
        self.assertNotEqual(v.turn(QUESTION)[1]["route"],"notice_messenger")
