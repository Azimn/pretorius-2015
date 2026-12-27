import unittest
from pach import Individual
from pach_question_purpose import QuestionPurposeVisit

class QuestionPurposeTests(unittest.TestCase):
 def visit(self, q="I am a printer."):
  v=QuestionPurposeVisit(Individual(),"visitor");v.turn(q);return v
 def test_explanation_retains_original_question(self):
  v=self.visit();slot=v._question_slot[1]
  r,t=v.turn("Why do you ask?")
  self.assertEqual(t["route"],"question_purpose");self.assertEqual(slot,v._question_slot[1])
  self.assertTrue(t["question_retained"]);self.assertFalse(t["verified_fact"])
  r,t=v.turn("I like reading proofs.");self.assertEqual(t["route"],"question_return")
  self.assertEqual(t["question"],slot.question)
  self.assertEqual(v.individual.visitor_reports,{})
 def test_five_subjects(self):
  for q,answer in [("I have taken up painting.","I liked the colours in the garden."),
                   ("I am a printer.","I like reading proofs."),
                   ("I am a bookbinder.","I like sewing the sections."),
                   ("I am an optician.","I like grinding lenses."),
                   ("I have taken up gardening.","I wanted to grow plants from cuttings.")]:
   v=self.visit(q)
   self.assertEqual(v.turn("What made you ask that?")[1]["route"],"question_purpose")
   self.assertEqual(v.turn(answer)[1]["route"],"question_return")
 def test_decline_closes(self):
  for before in (False,True):
   v=self.visit()
   if before:v.turn("Why are you interested?")
   t=v.turn("I would rather not answer.")[1];self.assertEqual(t["answer_kind"],"decline")
   self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer)
   self.assertNotEqual(v.turn("I like reading proofs.")[1]["route"],"question_return")
 def test_pivot_and_repeat(self):
  v=self.visit();v.turn("Good evening.")
  self.assertNotEqual(v.turn("What made you ask that?")[1]["route"],"question_purpose")
  self.assertNotEqual(v.turn("I like reading proofs.")[1]["route"],"question_return")
 def test_repeated_purpose_closes_without_reopening(self):
  v=self.visit();v.turn("Why do you ask?")
  r,t=v.turn("Why do you ask?")
  self.assertEqual(t["answer_kind"],"repeat")
  self.assertFalse(t["question_retained"])
  self.assertIsNone(v._missed_answer)
  self.assertNotEqual(v.turn("I was answering your question.")[1]["route"],"missed_answer_correction")
  self.assertNotEqual(v.turn("I like reading proofs.")[1]["route"],"question_return")
 def test_quoted_compound_other_scope(self):
  for q in ('"Why do you ask?"','Why do you ask? Fetch my coat.','Why do you ask about my sister?','You are my assistant. Why do you ask?'):
   v=self.visit();self.assertNotEqual(v.turn(q)[1]["route"],"question_purpose")
   self.assertNotEqual(v.turn("I like reading proofs.")[1]["route"],"question_return")
if __name__=="__main__":unittest.main()
