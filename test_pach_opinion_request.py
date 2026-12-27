import unittest
from pach import Individual
from pach_opinion_request import OpinionRequestVisit, opinion_request
from pach_opinion_acknowledgment import OpinionAcknowledgmentVisit
from pach_opinions500 import BANK

class OpinionRequestTests(unittest.TestCase):
 def test_all_titles(self):
  for key,card in BANK.items():
   for form in ["What are your thoughts on {}?","What is your take on {}?","May I ask your opinion of {}?","How do you regard {}?"]:
    self.assertEqual(opinion_request(form.format(card.topic)),key)
 def test_live_exact_and_followup(self):
  v=OpinionRequestVisit(Individual(),"visitor");raw="What are your thoughts on a polished instrument?"
  r,t=v.turn(raw)
  self.assertEqual(r,BANK["polished instrument"].speech)
  self.assertEqual(t["retrieved"],[BANK["polished instrument"].id+":request_paraphrase"])
  self.assertEqual(v.history[-1],(raw,r))
  self.assertEqual(t["calls"],0)
  self.assertFalse(t["verified_fact"]);self.assertFalse(t["durable_preference"]);self.assertFalse(t["commitment_created"])
  self.assertEqual(v.individual.visitor_reports,{})
  self.assertEqual(v.turn("I see your point.")[1]["route"],"opinion_acknowledgment")
  self.assertEqual(v.turn("Why do you say that?")[1]["route"],"opinion500")
  self.assertNotEqual(v.turn("Why do you say that?")[1]["route"],"opinion500")
 def test_rejections(self):
  for raw in ["What are your thoughts on a polished instrument and a repaired clock?", "What are your thoughts on a polished / instrument?", "What are your thoughts on my polished instrument?", "What are your thoughts on a polished instrument? Fetch my coat.", '"What are your thoughts on a polished instrument?"', "What are your thoughts on a polished instrument.", "What are not your thoughts on a polished instrument?", "May I ask your opinion of a polished instrument if it is mine?", "What are your thoughts on a polished instrument??"]:
   self.assertIsNone(opinion_request(raw))
   b=OpinionAcknowledgmentVisit(Individual(),"v");c=OpinionRequestVisit(Individual(),"v")
   br,bt=b.turn(raw);cr,ct=c.turn(raw);bt.pop("elapsed_ms");ct.pop("elapsed_ms");self.assertEqual((br,bt),(cr,ct))
 def test_previous_routes_win(self):
  for raw in ["What do you think of a polished instrument?", "What are your thoughts on a villain made charming?", "Good evening.", "What is your take on keeping a dead friend's letters?"]:
   b=OpinionAcknowledgmentVisit(Individual(),"v");c=OpinionRequestVisit(Individual(),"v")
   br,bt=b.turn(raw);cr,ct=c.turn(raw);bt.pop("elapsed_ms");ct.pop("elapsed_ms");self.assertEqual((br,bt),(cr,ct))
 def test_interruption_and_other_visitor(self):
  a=OpinionRequestVisit(Individual(),"a");b=OpinionRequestVisit(Individual(),"b")
  a.turn("What are your thoughts on a polished instrument?")
  self.assertNotEqual(b.turn("I see your point.")[1]["route"],"opinion_acknowledgment")
  a.turn("Good evening.")
  self.assertNotEqual(a.turn("I see your point.")[1]["route"],"opinion_acknowledgment")
