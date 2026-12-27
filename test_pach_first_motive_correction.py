import unittest
from pach import Individual
from pach_first_motive_correction import FirstMotiveCorrectionVisit

RAW="I like reading proofs on quiet days but I like setting type by hand."
CORRECTION="I meant that I enjoy reading proofs on busy days."
class FirstMotiveCorrectionTests(unittest.TestCase):
 def visit(self,opening="I am a printer.",answer=RAW,name="visitor"):
  v=FirstMotiveCorrectionVisit(Individual(),name);v.turn(opening);v.turn(answer);return v
 def test_first_only(self):
  for raw,label in [(CORRECTION,"busy"),("I meant that I like correcting proofs generally.","general"),("I meant that I like reading proofs on quiet days.","quiet")]:
   v=self.visit();r,t=v.turn(raw)
   self.assertEqual(t["route"],"first_motive_correction")
   self.assertEqual(t["qualified_answers"],[{"answer_kind":"proofs","context":label},{"answer_kind":"hand_type","context":None}])
   self.assertEqual(t["superseded_context"],"quiet")
   self.assertEqual(t["answer_source"],"visitor_correction")
   for key in ["verified_fact","durable_preference","commitment_created","contrast_pending"]:self.assertFalse(t[key])
   self.assertIsNone(v._contrast_pending);self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer)
   self.assertEqual(v.individual.visitor_reports,{})
   self.assertNotEqual(v.turn(raw)[1]["route"],"first_motive_correction")
 def test_reject_wrong_scope(self):
  for raw in ["I meant that I like setting type by hand on busy days.","I meant that I like the wages on busy days.","I meant that I like reading proofs.", "I didn't mean that I enjoy reading proofs on busy days.",'"'+CORRECTION+'"',CORRECTION[:-1]+"? ",CORRECTION[:-1]+" if paid.",CORRECTION+" Fetch my coat."]:
   v=self.visit();self.assertNotEqual(v.turn(raw)[1]["route"],"first_motive_correction");self.assertIsNone(v._contrast_pending)
 def test_expired(self):
  for raw in ["Good evening.","On busy days.","I prefer not to say.","I meant both on busy days."]:
   v=self.visit();v.turn(raw);self.assertNotEqual(v.turn(CORRECTION)[1]["route"],"first_motive_correction")
 def test_other_visitor(self):
  a=self.visit();b=FirstMotiveCorrectionVisit(Individual(),"other");b.turn("Good evening.");self.assertNotEqual(b.turn(CORRECTION)[1]["route"],"first_motive_correction");self.assertEqual(a.turn(CORRECTION)[1]["route"],"first_motive_correction")
 def test_binder(self):
  v=self.visit("I work as a bookbinder.","I enjoy repairing damaged spines on busy days but I enjoy sewing the sections.")
  _,t=v.turn("I meant that I like repairing damaged spines on quiet days.")
  self.assertEqual(t["qualified_answers"],[{"answer_kind":"spines","context":"quiet"},{"answer_kind":"sewing","context":None}])
 def test_existing(self):
  for raw,route in [("On busy days.","contrast_clarification"),("I prefer not to say.","contrast_decline"),("I meant both generally.","contrast_correction")]:
   self.assertEqual(self.visit().turn(raw)[1]["route"],route)
