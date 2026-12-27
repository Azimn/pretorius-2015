import unittest
from pach import Individual
from pach_contrast_decline import ContrastDeclineVisit,contrast_decline_response

RAW="I like reading proofs on quiet days but I like setting type by hand."
class ContrastDeclineTests(unittest.TestCase):
 def visit(self,opening="I am a printer.",answer=RAW):
  v=ContrastDeclineVisit(Individual(),"visitor");v.turn(opening);v.turn(answer);return v
 def test_refusal_never_answers(self):
  for raw in ["I would rather not answer.","I prefer not to say.","I'd rather not distinguish between them.","I would rather leave that undecided.","I don't wish to make that distinction."]:
   v=self.visit();r,t=v.turn(raw)
   self.assertEqual(t["route"],"contrast_decline")
   self.assertEqual(t["qualified_answers"],[{"answer_kind":"proofs","context":"quiet"},{"answer_kind":"hand_type","context":None}])
   self.assertFalse(t["verified_fact"]);self.assertFalse(t["durable_preference"]);self.assertFalse(t["commitment_created"]);self.assertNotIn("?",r)
   self.assertIsNone(v._contrast_pending);self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer)
   self.assertEqual(v.individual.visitor_reports,{})
   self.assertNotEqual(v.turn("On busy days.")[1]["route"],"contrast_clarification")
 def test_exact_scope(self):
  for raw in ['"I prefer not to say."',"I prefer not to say if paid.","I prefer not to say?","I prefer not to say. Fetch my coat.","I don't prefer not to say.","I'm not sure."]:
   v=self.visit();self.assertNotEqual(v.turn(raw)[1]["route"],"contrast_decline")
   self.assertIsNone(v._contrast_pending)
 def test_different_roles(self):
  b="I enjoy sewing the sections on busy days but I enjoy repairing damaged spines."
  self.assertNotEqual(self.visit("I am a bookbinder.",b).turn("I prefer not to say.")[0],
                      self.visit("I have taken up binding books.",b).turn("I prefer not to say.")[0])
 def test_expire(self):
  for x in ["Good evening.","On busy days.","I prefer not to say."]:
   v=self.visit();v.turn(x);self.assertNotEqual(v.turn("I prefer not to say.")[1]["route"],"contrast_decline")
 def test_original_question_and_positive_answer(self):
  v=ContrastDeclineVisit(Individual(),"visitor");v.turn("I am a printer.");self.assertEqual(v.turn("I prefer not to say.")[1]["route"],"question_purpose")
  self.assertEqual(self.visit().turn("On busy days.")[1]["route"],"contrast_clarification")
 def test_cross_visitor(self):
  a=self.visit();b=ContrastDeclineVisit(Individual(),"different");self.assertNotEqual(b.turn("I prefer not to say.")[1]["route"],"contrast_decline")
  self.assertEqual(a.turn("I prefer not to say.")[1]["route"],"contrast_decline")
