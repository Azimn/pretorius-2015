import unittest,json
from pathlib import Path
from pach import Individual
from pach_literary_judgment import LiteraryJudgmentVisit,literary_opening,literary_move

class LiteraryJudgmentTests(unittest.TestCase):
    def test_frozen(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-literary-judgment/cases.json').read_text())
        expected={'judgment':4,'reported_action':4,'detail_then_opinion':5,'opposite':4,'positive':3,
                  'closure':2,'uncertainty':4,'repeat':2,'out_of_order':1,'wrong_direction':1,'expiry':1,
                  'unsupported_author_fact':1,'other_work':1}
        for name,qs in cases.items():
            v=LiteraryJudgmentVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                self.assertEqual(t['route'].startswith('literary_judgment_'),i<expected.get(name,0),(name,i,r))
                if i<expected.get(name,0):
                    self.assertEqual(v.history[-1],(q,r))
                    self.assertEqual(t['calls'],0)
                    for f in ('verified_fact','author_intent_confirmed','read_book','commitment_created','physical_action'):
                        self.assertFalse(t[f])
    def test_receipt_binding(self):
        a,b=LiteraryJudgmentVisit(Individual(),'A'),LiteraryJudgmentVisit(Individual(),'B')
        q="I read a story in which the least respectable character was the only one who acted honourably at the end."
        a.turn(q)
        c="The ending seemed to me more interesting than the rest of the story."
        self.assertEqual(b.turn(c)[1]['route'],'repair')
        a.history[-1]=(q,"not the delivered reply")
        self.assertEqual(a.turn(c)[1]['route'],'repair')
    def test_grammar(self):
        self.assertIsNone(literary_opening("I read a story in which the least respectable character was the only one who acted badly at the end."))
        self.assertIsNone(literary_move("The author nevertheless punished him in the final chapter and rewarded the hero.","unlikely_virtue","reported_action","she"))
        self.assertIsNone(literary_move("I wonder if the author was afraid that the readers would approve of the wrong person. Tell me why.","unlikely_virtue","reader_less"))
        self.assertIsNone(literary_move("I shall not look for a better book.","unlikely_virtue","reader_less"))
