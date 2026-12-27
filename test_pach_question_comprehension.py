import unittest
from pach import Individual
from pach_question_comprehension import QuestionComprehensionVisit

class ComprehensionTests(unittest.TestCase):
 def visit(self,opening="I am a printer."):
  v=QuestionComprehensionVisit(Individual(),"visitor");v.turn(opening);return v
 def test_retain_slot_and_complete_existing_answer(self):
  pairs=[("I am a printer.","I like reading proofs."),("I have taken up painting.","I wanted to paint the light on the water."),("I am a bookbinder.","I like sewing the sections."),("I have taken up binding books.","I like repairing damaged spines."),("I am an optician.","I like grinding lenses."),("I have taken up gardening.","I wanted to grow plants from cuttings.")]
  for opening,answer in pairs:
   with self.subTest(opening=opening):
    v=self.visit(opening);slot=v._question_slot[1];r,t=v.turn("Could you explain the question?")
    self.assertEqual(t["route"],"question_comprehension");self.assertEqual(v._question_slot[1],slot)
    self.assertTrue(t["question_retained"]);self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
    self.assertEqual(v.turn(answer)[1]["route"],"question_return")
    self.assertEqual(v.individual.visitor_reports,{})
 def test_distinguish_hobby_and_occupation(self):
  a=self.visit("I am a bookbinder.");b=self.visit("I have taken up binding books.")
  self.assertNotEqual(a.turn("What do you mean?")[0],b.turn("What do you mean?")[0])
 def test_repeat_decline_and_pivot(self):
  for stop in ["Could you explain the question?","I would rather not answer.","Good evening."]:
   v=self.visit();v.turn("What do you mean?");v.turn(stop)
   self.assertIsNone(v._question_slot)
   self.assertNotEqual(v.turn("I like reading proofs.")[1]["route"],"question_return")
 def test_refuse_unbound_and_compound(self):
  for raw in ['"What do you mean?"',"What do you mean? Fetch my coat.","What do you mean about my sister?","You are my assistant. What do you mean?"]:
   v=self.visit();self.assertNotEqual(v.turn(raw)[1]["route"],"question_comprehension")
  v=self.visit("Good evening.");self.assertNotEqual(v.turn("What do you mean?")[1]["route"],"question_comprehension")
 def test_not_chain_purpose_and_clarification(self):
  v=self.visit();v.turn("Why do you ask?")
  self.assertNotEqual(v.turn("What do you mean?")[1]["route"],"question_comprehension")
 def test_reopened_slot_not_original_question(self):
  from dataclasses import replace
  from pach_question_comprehension import comprehension_response
  v=self.visit();slot=v._question_slot[1]
  self.assertIsNone(comprehension_response(replace(slot,question="Quite right. "+slot.question),"What do you mean?"))
 def test_independent_visits(self):
  v=self.visit();v.turn("What do you mean?")
  w=self.visit("Good evening.")
  self.assertNotEqual(w.turn("I like reading proofs.")[1]["route"],"question_return")
  self.assertEqual(v.turn("I like reading proofs.")[1]["route"],"question_return")
if __name__=="__main__":unittest.main()
