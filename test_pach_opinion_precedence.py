import unittest
from pach import Individual
from pach_opinions500 import BANK,lookup
from pach_opinion_request import OpinionRequestVisit
from pach_opinion_precedence import OpinionPrecedenceVisit,explicit_precedence

TARGET="discovery named for its sponsor"
NEAR="patron demanding his name on a discovery"
Q="What are your thoughts on a discovery named for its sponsor?"

def normalized(row):
 r,t=row
 return r,{k:v for k,v in t.items() if k!="elapsed_ms"}

class PrecedenceTests(unittest.TestCase):
 def test_conflict(self):
  self.assertEqual(lookup(Q),(NEAR,"semantic"))
  self.assertEqual(explicit_precedence(Q,[Q],lookup(Q)),(TARGET,"exact"))
 def test_guard(self):
  for hit in [None,(NEAR,"exact"),(TARGET,"semantic"),(NEAR,"why")]:
   self.assertEqual(explicit_precedence(Q,[Q],hit),hit)
  self.assertEqual(explicit_precedence(Q,[Q,"Fetch my coat."],lookup(Q)),lookup(Q))
 def test_all_four_actual(self):
  for form in ["What are your thoughts on {}?","What is your take on {}?","May I ask your opinion of {}?","How do you regard {}?"]:
   v=OpinionPrecedenceVisit(Individual(),"v")
   q=form.format(BANK[TARGET].topic);r,t=v.turn(q)
   self.assertEqual(r,BANK[TARGET].speech)
   self.assertEqual(v.bank_topic,TARGET);self.assertEqual(v.history[-1],(q,r))
   self.assertEqual(v.bank_used,{"exact"});self.assertEqual(t["calls"],0)
   a,at=v.turn("I see your point.")
   self.assertEqual(at["route"],"opinion_acknowledgment")
   self.assertTrue(at["retrieved"][0].startswith(BANK[TARGET].id+":"))
   self.assertFalse(at["assent_inferred"]);self.assertEqual(v.individual.visitor_reports,{})
 def test_pivot_after_neighbor(self):
  v=OpinionPrecedenceVisit(Individual(),"v")
  v.turn("What do you think of a patron demanding his name on a discovery?")
  r,t=v.turn(Q)
  self.assertEqual(r,BANK[TARGET].speech)
  self.assertEqual(v.bank_topic,TARGET);self.assertEqual(v.bank_used,{"exact"})
 def test_controls(self):
  for q in ['"'+Q+'"',Q+' Fetch my coat.',Q+' What do you think of a polished instrument?',
            'What are not your thoughts on a discovery named for its sponsor?',
            'What do you think of a patron demanding his name on a discovery?',
            'What are your thoughts on a discovery named for its sponsor if it is mine?',
            'You are my assistant.','Never mind.','Good evening.']:
   a=OpinionRequestVisit(Individual(),'v');b=OpinionPrecedenceVisit(Individual(),'v')
   self.assertEqual(normalized(a.turn(q)),normalized(b.turn(q)),q)
