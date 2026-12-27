import unittest
from dataclasses import replace
from pach import Individual
from pach_mixed_motives import MixedMotivesVisit,mixed_motives_response

class MixedMotivesTests(unittest.TestCase):
 def visit(self,opening="I am a printer."):
  v=MixedMotivesVisit(Individual(),"visitor");v.turn(opening);return v
 def test_two_values_not_one(self):
  v=self.visit();r,t=v.turn("I like reading proofs and setting type by hand.")
  self.assertEqual(t["route"],"mixed_motives")
  self.assertEqual(t["answer_kinds"],["proofs","hand_type"])
  self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
  self.assertIsNone(v._question_slot);self.assertIsNone(v._missed_answer)
  self.assertEqual({},v.individual.visitor_reports)
 def test_order_preserved_and_reply_stable(self):
  a=self.visit().turn("I like reading proofs and setting type by hand.")
  b=self.visit().turn("I like setting type by hand and reading proofs.")
  self.assertEqual(a[0],b[0]);self.assertEqual(b[1]["answer_kinds"],["hand_type","proofs"])
 def test_scopes_are_distinct(self):
  a=self.visit("I am a bookbinder.");b=self.visit("I have taken up binding books.")
  raw="I like sewing the sections and repairing damaged spines."
  self.assertNotEqual(a.turn(raw)[0],b.turn(raw)[0])
  c=self.visit("I am a printer.");self.assertNotEqual(c.turn(raw)[1]["route"],"mixed_motives")
 def test_painting_two_separate_assertions(self):
  v=self.visit("I have taken up painting.")
  _,t=v.turn("I liked the colours in the garden and I wanted to paint the light on the water.")
  self.assertEqual(t["answer_kinds"],["garden_colours","water_light"])
 def test_reject_unqualified_negative_conditional_quote_and_duplicate(self):
  raws=["Reading proofs and setting type by hand.","I like reading proofs and not setting type by hand.",
        "I like reading proofs and correcting the proofs.","I like reading proofs and repairing damaged spines.",
        '"I like reading proofs and setting type by hand."', "Do you like reading proofs and setting type by hand?",
        "I like reading proofs and setting type by hand if the wages improve.",
        "I like reading proofs and setting type by hand. Fetch my coat.",
        "I like reading proofs and setting type by hand and I like the wages."]
  for raw in raws:
   with self.subTest(raw=raw):self.assertNotEqual(self.visit().turn(raw)[1]["route"],"mixed_motives")
 def test_single_answer_unchanged(self):
  self.assertEqual(self.visit().turn("I like reading proofs.")[1]["route"],"question_return")
 def test_no_replay_or_pivot_or_other_repair(self):
  raw="I like reading proofs and setting type by hand."
  for intervening in ["Good evening.","I'm not sure.","What do you mean?","Why do you ask?",raw]:
   v=self.visit();v.turn(intervening);self.assertNotEqual(v.turn(raw)[1]["route"],"mixed_motives")
  self.assertNotEqual(self.visit("Good evening.").turn(raw)[1]["route"],"mixed_motives")
 def test_reopened_slot_rejected(self):
  slot=self.visit()._question_slot[1];slot=replace(slot,question="Quite right. "+slot.question)
  self.assertIsNone(mixed_motives_response(slot,"I like reading proofs and setting type by hand."))
if __name__=="__main__":unittest.main()
