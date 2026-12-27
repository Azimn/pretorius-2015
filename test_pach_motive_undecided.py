import unittest
from pach import Individual
from pach_motive_undecided import MotiveUndecidedVisit

RAW="I like reading proofs on quiet days but I like setting type by hand."
ANSWER="I meant that I like reading proofs on busy days but I'm not sure when I enjoy setting type by hand."
class MotiveUndecidedTests(unittest.TestCase):
 def visit(self,opening="I am a printer.",answer=RAW,name="visitor"):
  v=MotiveUndecidedVisit(Individual(),name);v.turn(opening);v.turn(answer);return v
 def test_first_and_uncertainty(self):
  for raw,label in [(ANSWER,"busy"),("I meant that I like correcting proofs on quiet days but I am not sure when I like setting the type by hand.","quiet"),("I meant that I enjoy reading proofs generally but I haven't decided when I like setting type by hand.","general")]:
   v=self.visit();r,t=v.turn(raw)
   self.assertEqual(t["route"],"motive_undecided")
   self.assertEqual(t["qualified_answers"],[{"answer_kind":"proofs","context":label},{"answer_kind":"hand_type","context":None}])
   self.assertEqual(t["superseded_context"],"quiet");self.assertEqual(t["second_context_status"],"visitor_uncertain")
   self.assertEqual(t["answer_source"],"visitor_correction_and_uncertainty");self.assertEqual(t["calls"],0)
   for key in ["verified_fact","durable_preference","commitment_created","contrast_pending"]:self.assertFalse(t[key])
   self.assertIsNone(v._contrast_pending);self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer)
   self.assertEqual(v.individual.visitor_reports,{})
   self.assertNotEqual(v.turn(raw)[1]["route"],"motive_undecided")
 def test_reject_wrong_scope(self):
  for raw in ["I meant that I like reading proofs generally but I'm not sure when I like the wages.","I meant that I like reading proofs generally but I'm not sure when I like reading proofs.","I meant that I like setting type by hand generally but I'm not sure when I like reading proofs.","I meant that I like reading proofs generally but I'm not sure.",'"'+ANSWER+'"',ANSWER[:-1]+"?",ANSWER[:-1]+" if paid.",ANSWER+" Fetch my coat.","I didn't mean that"+ANSWER[12:]]:
   v=self.visit();self.assertNotEqual(v.turn(raw)[1]["route"],"motive_undecided");self.assertIsNone(v._contrast_pending)
 def test_expired(self):
  for raw in ["Good evening.","On busy days.","I prefer not to say.","I meant both on busy days.","As for setting type by hand, I meant generally."]:
   v=self.visit();v.turn(raw);self.assertNotEqual(v.turn(ANSWER)[1]["route"],"motive_undecided")
 def test_other_visitor(self):
  a=self.visit();b=MotiveUndecidedVisit(Individual(),"other");b.turn("Good evening.");self.assertNotEqual(b.turn(ANSWER)[1]["route"],"motive_undecided");self.assertEqual(a.turn(ANSWER)[1]["route"],"motive_undecided")
 def test_binder(self):
  v=self.visit("I work as a bookbinder.","I enjoy repairing damaged spines on busy days but I enjoy sewing the sections.")
  _,t=v.turn("I meant that I enjoy repairing damaged spines on quiet days but I haven't decided when I like sewing the sections.")
  self.assertEqual(t["qualified_answers"],[{"answer_kind":"spines","context":"quiet"},{"answer_kind":"sewing","context":None}])
 def test_wages(self):
  v=self.visit(answer="I like setting type by hand on quiet days but I like the wages.")
  self.assertEqual(v.turn("I meant that I like setting type by hand generally but I'm not sure when I like the wages.")[1]["route"],"motive_undecided")
 def test_existing(self):
  for raw,route in [("On busy days.","contrast_clarification"),("I prefer not to say.","contrast_decline"),("I meant both generally.","contrast_correction"),("I meant that I like reading proofs generally.","first_motive_correction"),("As for setting type by hand, I meant generally.","named_second_motive")]:
   self.assertEqual(self.visit().turn(raw)[1]["route"],route)
