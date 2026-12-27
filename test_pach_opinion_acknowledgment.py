import unittest
from pach import Individual
from pach_opinion_acknowledgment import OpinionAcknowledgmentVisit, opinion_acknowledgment

Q="What do you think of a polished instrument?"
ACK="I see your point."
class OpinionAckTests(unittest.TestCase):
 def visit(self,name="a"):
  v=OpinionAcknowledgmentVisit(Individual(),name)
  v.turn(Q)
  return v
 def test_reusable_three_categories(self):
  for raw,kind in [(ACK,"understanding"),("That is a fair distinction.","distinction"),("I hadn't thought of it that way.","novel_perspective")]:
   v=self.visit();old=v.history[-1][1]
   r,t=v.turn(raw)
   self.assertEqual(t["route"],"opinion_acknowledgment")
   self.assertEqual(t["acknowledgment_kind"],kind)
   self.assertEqual(t["basis_reply"],old)
   self.assertEqual(t["calls"],0)
   for key in ("assent_inferred","verified_fact","durable_preference","commitment_created"):self.assertFalse(t[key])
   self.assertEqual(v.individual.visitor_reports,{})
   self.assertEqual(v.turn("Why do you say that?")[1]["route"],"opinion500")
   self.assertNotEqual(v.turn("Why do you say that?")[1]["route"],"opinion500")
 def test_ack_no_repeat_license(self):
  v=self.visit();v.turn("Why do you say that?")
  self.assertEqual(v.turn(ACK)[1]["route"],"opinion_acknowledgment")
  self.assertNotEqual(v.turn("Why do you say that?")[1]["route"],"opinion500")
 def test_unbound_repeated_and_interrupted(self):
  v=self.visit();v.turn(ACK);self.assertNotEqual(v.turn(ACK)[1]["route"],"opinion_acknowledgment")
  v=self.visit();v.turn("Good evening.");self.assertNotEqual(v.turn(ACK)[1]["route"],"opinion_acknowledgment")
  a=self.visit();b=OpinionAcknowledgmentVisit(Individual(),"b")
  self.assertNotEqual(b.turn(ACK)[1]["route"],"opinion_acknowledgment")
  self.assertEqual(a.turn(ACK)[1]["route"],"opinion_acknowledgment")
 def test_negation_and_unrelated(self):
  for raw in ['"'+ACK+'"', "I see your point?", "I don't see your point.", ACK+" Fetch my coat.", "I see your point about painting.", "I see your point if you are right.", "I see."]:
   self.assertIsNone(opinion_acknowledgment(raw))
   self.assertNotEqual(self.visit().turn(raw)[1]["route"],"opinion_acknowledgment")
 def test_multi_subject(self):
  v=OpinionAcknowledgmentVisit(Individual(),"a");v.turn(Q+" What do you think of negative results?")
  self.assertNotEqual(v.turn(ACK)[1]["route"],"opinion_acknowledgment")
 def test_stronger_topic(self):
  v=self.visit();v.turn(ACK)
  r,t=v.turn("What do you think of negative results?")
  self.assertEqual(t["route"],"opinion500");self.assertIn("disappoints",r)
