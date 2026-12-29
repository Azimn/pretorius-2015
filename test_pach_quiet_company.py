import unittest
from pach import Individual
from pach_quiet_company import QuietCompanyVisit, quiet_opening, quiet_decline
from pach_objection_transfer import ObjectionTransferVisit

class QuietCompanyTests(unittest.TestCase):
    def new(self,name="Visitor"):
        return QuietCompanyVisit(Individual(),name)

    def test_compositional_opening(self):
        for q in ("I had a rather wearying journey and would rather sit quietly.",
                  "I feel quite exhausted and would prefer a little quiet.",
                  "I have had a very long morning and do not much feel like talking."):
            r,t=self.new().turn(q)
            self.assertEqual(t["route"],"quiet_company_opening")
            self.assertNotIn("?",r)
            self.assertFalse(t["verified_fact"])
            self.assertFalse(t["physical_action"])

    def test_decline_once_and_topic_change(self):
        a=self.new()
        a.turn("A little quiet company would be welcome.")
        self.assertEqual(a.turn("I do not much wish to explain.")[1]["route"],"quiet_company_decline")
        self.assertNotEqual(a.turn("I do not much wish to explain.")[1]["route"],"quiet_company_decline")
        self.assertEqual(a.turn("What do you think of genteel coercion?")[1]["route"],"opinion500")
        self.assertEqual(a.turn("Why?")[1]["route"],"opinion_reason")

    def test_actor_and_expiry(self):
        a,b=self.new("Ada"),self.new("Clara")
        a.turn("I should like a little silence.")
        self.assertNotEqual(b.turn("No need to ask me about it.")[1]["route"],"quiet_company_decline")
        a.turn("What do you think of genteel coercion?")
        self.assertNotEqual(a.turn("No need to ask me about it.")[1]["route"],"quiet_company_decline")

    def test_guard(self):
        for q in ('"I would appreciate some quiet company."',
                  'I would appreciate some quiet company?',
                  'My mother would appreciate some quiet company.',
                  'I am tired and would prefer a little quiet after the medicine.',
                  'I am tired and would rather not sit quietly.',
                  'I feel very tired and have a fever.'):
            self.assertFalse(quiet_opening(q))
            self.assertEqual(self.new().turn(q)[0],ObjectionTransferVisit(Individual(),"Visitor").turn(q)[0])
        self.assertFalse(quiet_decline("No need to ask me about it. What happened?"))

    def test_variation(self):
        a=self.new()
        r,t=a.turn("I would appreciate some quiet company.")
        s,u=a.turn("I should like a little silence.")
        self.assertEqual((t["route"],u["route"]),("quiet_company_opening","quiet_company_opening"))
        self.assertNotEqual(r,s)
