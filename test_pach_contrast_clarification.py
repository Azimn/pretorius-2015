import unittest
from pach import Individual
from pach_contrast_clarification import ContrastClarificationVisit,contrast_question,contrast_answer

RAW="I like reading proofs on quiet days but I like setting type by hand."
class ContrastClarificationTests(unittest.TestCase):
 def visit(self,opening="I am a printer."):
  v=ContrastClarificationVisit(Individual(),"visitor");v.turn(opening);return v
 def test_no_inference(self):
  v=self.visit();r,t=v.turn(RAW)
  self.assertEqual(t["qualified_answers"],[{"answer_kind":"proofs","context":"quiet"},{"answer_kind":"hand_type","context":None}])
  self.assertIn("or generally?",r);self.assertIsNotNone(v._contrast_pending)
  self.assertIsNone(v._question_slot);self.assertEqual(v.individual.visitor_reports,{})
 def test_resolve(self):
  for a,label in [("On busy days.","busy"),("Generally.","general"),("On quiet days.","quiet")]:
   v=self.visit();v.turn(RAW);r,t=v.turn(a)
   self.assertEqual(t["phase"],"resolve");self.assertEqual(t["qualified_answers"][1]["context"],label)
   self.assertFalse(t["durable_preference"]);self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
   self.assertIsNone(v._contrast_pending);self.assertEqual(v.individual.visitor_reports,{})
   self.assertNotEqual(v.turn(a)[1]["route"],"contrast_clarification")
 def test_reject_and_expire(self):
  for x in ["On Sundays.","Not on busy days.",'"On busy days."',"On busy days. Fetch my coat.","On busy days?","On busy days if paid.","Good evening.","I'm not sure."]:
   v=self.visit();v.turn(RAW);self.assertNotEqual(v.turn(x)[1]["route"],"contrast_clarification");self.assertNotEqual(v.turn("On busy days.")[1]["route"],"contrast_clarification")
 def test_no_scope(self):
  self.assertNotEqual(self.visit("Good evening.").turn(RAW)[1]["route"],"contrast_clarification")
  self.assertNotEqual(self.visit("I am a bookbinder.").turn(RAW)[1]["route"],"contrast_clarification")
 def test_other_routes(self):
  self.assertEqual(self.visit().turn(RAW[:-1]+" on busy days.")[1]["route"],"contextual_motives")
  self.assertEqual(self.visit().turn("I like reading proofs and setting type by hand.")[1]["route"],"mixed_motives")
 def test_cross_visitor(self):
  a=self.visit();b=self.visit();a.turn(RAW)
  self.assertNotEqual(b.turn("On busy days.")[1]["route"],"contrast_clarification")
 def test_original_claim_only(self):
  slot=self.visit()._question_slot[1]
  for x in [RAW.replace("setting type by hand","correcting proofs"),RAW.replace("I like setting","I do not like setting"),RAW[:-1]+" if paid.",'"'+RAW+'"',RAW+" I am a painter."]:
   self.assertIsNone(contrast_question(slot,x))
