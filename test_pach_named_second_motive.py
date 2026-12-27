import unittest
from pach import Individual
from pach_named_second_motive import NamedSecondMotiveVisit

RAW="I like reading proofs on quiet days but I like setting type by hand."
ANSWER="As for setting type by hand, I meant on busy days."
class NamedSecondMotiveTests(unittest.TestCase):
 def visit(self,opening="I am a printer.",answer=RAW,name="visitor"):
  v=NamedSecondMotiveVisit(Individual(),name);v.turn(opening);v.turn(answer);return v
 def test_named_second_only(self):
  for raw,label in [(ANSWER,"busy"),("As for setting the type by hand, I meant on quiet days.","quiet"),("As for setting type by hand, I meant generally.","general")]:
   v=self.visit();r,t=v.turn(raw)
   self.assertEqual(t["route"],"named_second_motive")
   self.assertEqual(t["qualified_answers"],[{"answer_kind":"proofs","context":"quiet"},{"answer_kind":"hand_type","context":label}])
   self.assertNotIn("superseded_context",t);self.assertEqual(t["answer_source"],"visitor_statement")
   self.assertEqual(t["calls"],0)
   for key in ["verified_fact","durable_preference","commitment_created","contrast_pending"]:self.assertFalse(t[key])
   self.assertIsNone(v._contrast_pending);self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer)
   self.assertEqual(v.individual.visitor_reports,{})
   self.assertNotEqual(v.turn(raw)[1]["route"],"named_second_motive")
 def test_reject_wrong_scope(self):
  for raw in ["As for reading proofs, I meant on busy days.","As for the wages, I meant generally.","As for setting type by hand, I meant something else.","As for setting type by hand, I didn't mean on busy days.",'"'+ANSWER+'"',ANSWER[:-1]+"?",ANSWER[:-1]+" if paid.",ANSWER+" Fetch my coat."]:
   v=self.visit();self.assertNotEqual(v.turn(raw)[1]["route"],"named_second_motive");self.assertIsNone(v._contrast_pending)
 def test_expired(self):
  for raw in ["Good evening.","On busy days.","I prefer not to say.","I meant both on busy days.","I meant that I like reading proofs generally."]:
   v=self.visit();v.turn(raw);self.assertNotEqual(v.turn(ANSWER)[1]["route"],"named_second_motive")
 def test_other_visitor(self):
  a=self.visit();b=NamedSecondMotiveVisit(Individual(),"other");b.turn("Good evening.");self.assertNotEqual(b.turn(ANSWER)[1]["route"],"named_second_motive");self.assertEqual(a.turn(ANSWER)[1]["route"],"named_second_motive")
 def test_binder(self):
  v=self.visit("I work as a bookbinder.","I enjoy repairing damaged spines on busy days but I enjoy sewing the sections.")
  _,t=v.turn("As for sewing the sections, I meant on quiet days.")
  self.assertEqual(t["qualified_answers"],[{"answer_kind":"spines","context":"busy"},{"answer_kind":"sewing","context":"quiet"}])
 def test_wages(self):
  v=self.visit(answer="I like setting type by hand on quiet days but I like the wages.")
  self.assertEqual(v.turn("As for the wages, I meant on busy days.")[1]["route"],"named_second_motive")
 def test_existing(self):
  for raw,route in [("On busy days.","contrast_clarification"),("I prefer not to say.","contrast_decline"),("I meant both generally.","contrast_correction"),("I meant that I like reading proofs generally.","first_motive_correction")]:
   self.assertEqual(self.visit().turn(raw)[1]["route"],route)
