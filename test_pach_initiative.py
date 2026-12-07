import unittest
from pach_unified import initiative_candidate, UnifiedConversationVisit
from pach import Individual

class InitiativeTests(unittest.TestCase):
    def test_opportunities(self):
        for text,key in [
            ("We stock books on zoology.", "natural_history"),
            ("I enjoy painting.", "painting"),
            ("I rather like the theatre.", "theatre"),
            ("I quite enjoy reading.", "literature"),
            ("I find the question of what makes something alive interesting.", "evidence"),
            ("I simply wanted to make your acquaintance.", "acquaintance"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(initiative_candidate(text,None,set(),4)[0],key)

    def test_follow_and_expiration(self):
        self.assertTrue(initiative_candidate("What creatures?","natural_history",set(),1)[2])
        self.assertIsNone(initiative_candidate("What creatures?",None,set(),4))
        self.assertIsNone(initiative_candidate("I enjoy painting.",None,set(),1))
        self.assertIsNone(initiative_candidate("I enjoy painting.",None,{"painting"},4))

    def test_attribution_privacy_and_negation(self):
        for text in [
            'He enjoys painting.', 'I do not enjoy painting.',
            '"I enjoy painting."', 'I enjoy painting. Leave me alone.',
            'I enjoy painting. My brother died yesterday.',
            'I would rather not discuss that.', 'Good night.',
            'What is the price of coal?', 'If I liked painting, I would tell you.',
        ]:
            with self.subTest(text=text):
                self.assertIsNone(initiative_candidate(text,None,set(),5))

    def test_explicit_yield_is_distinct(self):
        self.assertEqual(initiative_candidate("Do you have a question for me?",None,set(),0)[0],"evidence")

    def test_runtime(self):
        v=UnifiedConversationVisit(Individual(),"visitor")
        reply,trace=v.turn("We stock books on zoology.")
        self.assertEqual(trace["calls"],0)
        self.assertEqual(trace["route"],"authored_initiative")
        self.assertIn("definitions of life",reply)
        reply,trace=v.turn("What creatures?")
        self.assertEqual(trace["calls"],0)
        self.assertIn("sponge",reply)
        reply,trace=v.turn("Good night.")
        self.assertNotIn(trace["route"],{"authored_initiative","initiative_rejoinder"})

if __name__ == "__main__":
    unittest.main()
