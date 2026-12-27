import unittest
from dataclasses import replace
from pach import Individual
from pach_contextual_motives import ContextualMotivesVisit,contextual_motives_response

class ContextualMotivesTests(unittest.TestCase):
 def visit(self,opening="I am a printer."):
  v=ContextualMotivesVisit(Individual(),"visitor");v.turn(opening);return v
 def test_binding_and_scope(self):
  v=self.visit();reply,t=v.turn("I like reading proofs on quiet days but I like setting type by hand on busy days.")
  self.assertEqual(t["qualified_answers"],[{"answer_kind":"proofs","context":"quiet"},{"answer_kind":"hand_type","context":"busy"}])
  self.assertIn("proofs on quiet days",reply);self.assertIn("setting type by hand on busy",reply)
  self.assertFalse(t["durable_preference"]);self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
  self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer);self.assertEqual(v.individual.visitor_reports,{})
 def test_order_and_changed_assignment(self):
  a=self.visit().turn("I like reading proofs on quiet days but I enjoy setting type by hand on busy days.")
  b=self.visit().turn("I enjoy setting type by hand on busy days but I like reading proofs on quiet days.")
  c=self.visit().turn("I like reading proofs on busy days but I enjoy setting type by hand on quiet days.")
  self.assertEqual(a[0],b[0]);self.assertEqual(a[1]["qualified_answers"],b[1]["qualified_answers"][::-1])
  self.assertNotEqual(a[0],c[0]);self.assertIn("proofs on busy",c[0])
 def test_roles_distinct(self):
  raw="I like sewing the sections on quiet days but I like repairing damaged spines on busy days."
  self.assertNotEqual(self.visit("I am a bookbinder.").turn(raw)[0],self.visit("I have taken up binding books.").turn(raw)[0])
  self.assertNotEqual(self.visit().turn(raw)[1]["route"],"contextual_motives")
 def test_rejection(self):
  for raw in [
    "I like reading proofs on quiet days but I like correcting proofs on busy days.",
    "I like reading proofs on quiet days but I like setting type by hand on quiet days.",
    "I like reading proofs on quiet days but I do not like setting type by hand on busy days.",
    "I like reading proofs on quiet days but setting type by hand on busy days.",
    "I like reading proofs on quiet days but I like setting type by hand on busy days if I get paid.",
    '"I like reading proofs on quiet days but I like setting type by hand on busy days."',
    "I like reading proofs on quiet days but I like setting type by hand on busy days. Fetch my coat.",
    "I like reading proofs on quiet days but I like setting type by hand on busy days?",
    "I like reading proofs on quiet days but I like setting type by hand on busy days but I like the wages.",
    "I like reading proofs on quiet days but I like setting type by hand on Sundays."
  ]:
   with self.subTest(raw=raw):self.assertNotEqual(self.visit().turn(raw)[1]["route"],"contextual_motives")
 def test_slot_once(self):
  raw="I like reading proofs on quiet days but I like setting type by hand on busy days."
  for x in [raw,"Good evening.","I'm not sure.","What do you mean?","Why do you ask?"]:
   v=self.visit();v.turn(x);self.assertNotEqual(v.turn(raw)[1]["route"],"contextual_motives")
  self.assertNotEqual(self.visit("Good evening.").turn(raw)[1]["route"],"contextual_motives")
 def test_previous_routes(self):
  self.assertEqual(self.visit().turn("I like reading proofs and setting type by hand.")[1]["route"],"mixed_motives")
  self.assertEqual(self.visit().turn("I like reading proofs.")[1]["route"],"question_return")
 def test_reopened(self):
  slot=self.visit()._question_slot[1];slot=replace(slot,question="Quite right. "+slot.question)
  self.assertIsNone(contextual_motives_response(slot,"I like reading proofs on quiet days but I like setting type by hand on busy days."))
