import unittest
from pach import Individual
from pach_contrast_correction import ContrastCorrectionVisit

RAW="I like reading proofs on quiet days but I like setting type by hand."
class ContrastCorrectionTests(unittest.TestCase):
 def visit(self,opening="I am a printer.",answer=RAW):
  v=ContrastCorrectionVisit(Individual(),"visitor");v.turn(opening);v.turn(answer);return v
 def test_both_explicit_scope(self):
  for raw,ctx in [("I meant both on quiet days.","quiet"),("I meant both on busy days.","busy"),("I meant both generally.","general"),("Actually, both on busy days.","busy")]:
   v=self.visit();r,t=v.turn(raw)
   self.assertEqual(t["route"],"contrast_correction")
   self.assertEqual(t["qualified_answers"],[{"answer_kind":"proofs","context":ctx},{"answer_kind":"hand_type","context":ctx}])
   self.assertEqual(t["superseded_context"],"quiet")
   self.assertEqual(t["answer_source"],"visitor_correction")
   self.assertFalse(t["verified_fact"]);self.assertFalse(t["durable_preference"]);self.assertFalse(t["commitment_created"]);self.assertNotIn("?",r)
   self.assertIsNone(v._contrast_pending);self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer)
   self.assertEqual(v.individual.visitor_reports,{})
   self.assertNotEqual(v.turn("I meant both generally.")[1]["route"],"contrast_correction")
 def test_reject_ambiguous_or_compound(self):
  for raw in ['"I meant both on busy days."',"I meant both on busy days if paid.","I meant both on busy days?","I meant both on busy days. Fetch my coat.","I didn't mean both on busy days.","I meant both.","Actually, both."]:
   v=self.visit();self.assertNotEqual(v.turn(raw)[1]["route"],"contrast_correction")
   self.assertIsNone(v._contrast_pending)
 def test_binding_expiry(self):
  for x in ["Good evening.","On busy days.","I prefer not to say."]:
   v=self.visit();v.turn(x);self.assertNotEqual(v.turn("I meant both generally.")[1]["route"],"contrast_correction")
 def test_unbound(self):
  v=ContrastCorrectionVisit(Individual(),"visitor");v.turn("Good evening.");self.assertNotEqual(v.turn("I meant both generally.")[1]["route"],"contrast_correction")
 def test_cross_visitor(self):
  a=self.visit();b=ContrastCorrectionVisit(Individual(),"different");self.assertNotEqual(b.turn("I meant both generally.")[1]["route"],"contrast_correction")
  self.assertEqual(a.turn("I meant both generally.")[1]["route"],"contrast_correction")
 def test_original_paths(self):
  self.assertEqual(self.visit().turn("On busy days.")[1]["route"],"contrast_clarification")
  self.assertEqual(self.visit().turn("I prefer not to say.")[1]["route"],"contrast_decline")
 def test_binder(self):
  v=self.visit("I have taken up binding books.","I enjoy sewing the sections on busy days but I enjoy repairing damaged spines.")
  self.assertEqual(v.turn("I meant both on quiet days.")[1]["route"],"contrast_correction")
