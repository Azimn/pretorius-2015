import unittest
from pach import Individual
from pach_answer_uncertainty import AnswerUncertaintyVisit,uncertainty_response

class UncertaintyTests(unittest.TestCase):
 def visit(self,opening="I am a printer."):
  v=AnswerUncertaintyVisit(Individual(),"visitor");v.turn(opening);return v
 def test_six_scoped_answers(self):
  pairs=[("I am a printer.","I like reading proofs."),("I have taken up painting.","I wanted to paint the light on the water."),("I am a bookbinder.","I like sewing the sections."),("I have taken up binding books.","I like repairing damaged spines."),("I am an optician.","I like grinding lenses."),("I have taken up gardening.","I wanted to grow plants from cuttings.")]
  for opening,answer in pairs:
   with self.subTest(opening=opening):
    v=self.visit(opening);slot=v._question_slot[1];r,t=v.turn("I'm not sure.")
    self.assertEqual("answer_uncertainty",t["route"]);self.assertEqual("offer",t["answer_kind"])
    self.assertTrue(t["question_retained"]);self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
    self.assertEqual(slot,v._question_slot[1]);self.assertEqual("question_return",v.turn(answer)[1]["route"])
    self.assertEqual({},v.individual.visitor_reports)
 def test_refusal_not_uncertainty(self):
  v=self.visit();r,t=v.turn("I would rather not answer.")
  self.assertEqual("question_purpose",t["route"]);self.assertIsNone(v._question_slot)
 def test_repeat_decline_and_pivot(self):
  for stop in ["I still don't know.","I would rather not answer.","Good evening."]:
   v=self.visit();v.turn("I am not sure.");v.turn(stop);self.assertIsNone(v._question_slot)
   self.assertNotEqual("question_return",v.turn("I like reading proofs.")[1]["route"])
 def test_no_unbound_or_other_scope(self):
  for raw in ['"I am not sure."',"I am not sure. Fetch my coat.","I am not sure about the weather.","Are you sure?","I am not sure about your question."]:
   v=self.visit();self.assertNotEqual("answer_uncertainty",v.turn(raw)[1]["route"])
  v=self.visit("Good evening.");self.assertNotEqual("answer_uncertainty",v.turn("I am not sure.")[1]["route"])
 def test_no_chain_from_other_repairs(self):
  for clarification in ["What do you mean?","Why do you ask?"]:
   v=self.visit();v.turn(clarification);self.assertNotEqual("answer_uncertainty",v.turn("I'm not sure.")[1]["route"])
 def test_direct_answer_unchanged_and_type_distinction(self):
  v=self.visit();self.assertEqual("question_return",v.turn("I like reading proofs.")[1]["route"])
  a=self.visit("I am a bookbinder.");b=self.visit("I have taken up binding books.")
  self.assertNotEqual(a.turn("I'm not sure.")[0],b.turn("I'm not sure.")[0])
 def test_reject_reopened_slot(self):
  from dataclasses import replace
  v=self.visit();slot=replace(v._question_slot[1],question="Quite right. "+v._question_slot[1].question)
  self.assertIsNone(uncertainty_response(slot,"I'm not sure."))
 def test_visitor_isolation(self):
  v=self.visit();v.turn("I'm not sure.")
  w=self.visit("Good evening.");self.assertNotEqual("question_return",w.turn("I like reading proofs.")[1]["route"])
  self.assertEqual("question_return",v.turn("I like reading proofs.")[1]["route"])
if __name__=="__main__":unittest.main()
