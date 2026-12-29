import json,unittest
from pathlib import Path
from pach import Individual
from pach_portrait_judgment import PortraitJudgmentVisit,opening,portrait_move

class PortraitJudgmentTests(unittest.TestCase):
    def test_frozen(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-portrait-judgment/cases.json').read_text())
        expected={'age_motive':3,'likeness':4,'female_sitter':3,'uncertainty':4,'promise':3,'negative_judgment':3,
                  'wrong_actor':1,'expiry':1,'wrong_subject':1,'repeat':2,'closure':2}
        for name,qs in cases.items():
            v=PortraitJudgmentVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                self.assertEqual(t['route'].startswith('portrait_judgment_'),i<expected.get(name,0),(name,i,r))
                if i<expected.get(name,0):
                    self.assertEqual(v.history[-1],(q,r))
                    for f in ('verified_fact','motive_confirmed','seen_painting','commitment_created','physical_action'):
                        self.assertFalse(t[f])
                    self.assertEqual(t['calls'],0)
    def test_actor_and_actual_reply_binding(self):
        a,b=PortraitJudgmentVisit(Individual(),'A'),PortraitJudgmentVisit(Individual(),'B')
        q="A portrait of a friend has been shown. He says the artist has made him look too severe."
        a.turn(q)
        self.assertEqual(b.turn("The painting itself is good.")[1]['route'],'repair')
        a.history[-1]=(q,"not the delivered reply")
        self.assertEqual(a.turn("The painting itself is good.")[1]['route'],'repair')
    def test_pronouns_and_grammar(self):
        self.assertIsNone(opening("A portrait of a friend has been shown. He says the artist has made her look too old."))
        self.assertIsNone(portrait_move("I suspect she wanted a more flattering version of himself.","she","opening"))
        self.assertIsNone(portrait_move("I suspect he wanted a more flattering portrait. Tell me more.","he","opening"))
        self.assertIsNone(portrait_move("I suspect he did not want a more flattering portrait.","he","opening"))
