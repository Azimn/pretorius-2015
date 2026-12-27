import unittest
from pach import Individual
from pach_notice_channel import NoticeChannelVisit
from test_pach_notice_correction import OPEN,SENT,ACK,AGREED,OBJ,QUESTION

class ChannelTest(unittest.TestCase):
    def start(self,status=AGREED,correction="It turns out my letter never arrived."):
        v=NoticeChannelVisit(Individual(),"visitor")
        for q in (OPEN,"I promised to go.",SENT,status,correction):v.turn(q)
        return v
    def test_two_channels(self):
        for status,expected in [(AGREED,"agreed"),(OBJ,"objected")]:
            v=self.start(status)
            r,t=v.turn("My host told me in person.")
            self.assertEqual((t["letter_receipt"],t["response_channel"],t["host_response"]),("not_arrived","in_person",expected))
            self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
            self.assertEqual(v.turn("Has my host received it?")[1]["letter_receipt"],"not_arrived")
            self.assertEqual(v.turn(QUESTION)[1]["host_response"],expected)
            self.assertTrue(any(q==status for q,_ in v.history))
    def test_uncertain_and_changed(self):
        v=self.start(OBJ,"I cannot be certain my letter reached my host.")
        t=v.turn("My host telephoned me and said I need not come.")[1]
        self.assertEqual((t["letter_receipt"],t["response_channel"],t["host_response"]),("uncertain","telephone","agreed"))
        self.assertIn("uncertain",v.turn("Has my host received it?")[0])
    def test_adversarial_and_expired(self):
        for q in ('If my host told me in person.','She said, "My host told me in person."',
                  'My sister told me in person.','My host told me in person. Cancel it.','I think my host told me in person.'):
            v=self.start();self.assertNotEqual(v.turn(q)[1]["route"],"notice_channel")
            self.assertNotEqual(v.turn("My host told me in person.")[1]["route"],"notice_channel")
        v=self.start(ACK);self.assertNotEqual(v.turn("My host told me in person.")[1]["route"],"notice_channel")
    def test_unrelated_and_cross_visitor(self):
        v=self.start();v.turn("What is your favourite colour?")
        self.assertNotEqual(v.turn("My host told me in person.")[1]["route"],"notice_channel")
        self.assertNotEqual(NoticeChannelVisit(Individual(),"other").turn("My host told me in person.")[1]["route"],"notice_channel")
    def test_channel_cannot_repeat_as_new_answer(self):
        v=self.start();v.turn("My host told me in person.")
        self.assertNotEqual(v.turn("My host told me in person.")[1]["route"],"notice_channel")
