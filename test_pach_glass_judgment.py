import json, unittest
from pathlib import Path
from pach import Individual
from pach_glass_judgment import GlassJudgmentVisit, glass_opening, glass_move

class GlassJudgmentTests(unittest.TestCase):
    def test_frozen_routes(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-glass-judgment/cases.json').read_text())
        expected={'detail':5,'observation':4,'uncertain':4,'alternate':3,'wrong_actor':1,'repeat':2,'compound':1,'negated':1,'expired':1,'reopened':2,'unknown':1}
        for name,qs in cases.items():
            v=GlassJudgmentVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                self.assertEqual(t['route'].startswith('glass_judgment_'),i<expected.get(name,0),(name,i,r))
                if i<expected.get(name,0):
                    self.assertEqual(v.history[-1],(q,r))
                    self.assertEqual(t['calls'],0)
                    for f in ('verified_fact','observed_plate','verified_cause','experiment_performed','commitment_created','physical_action'):
                        self.assertFalse(t[f])
    def test_actor_and_receipt(self):
        a,b=GlassJudgmentVisit(Individual(),'A'),GlassJudgmentVisit(Individual(),'B')
        q="A colleague reports that a spot appeared on a glass plate after she breathed on it. She insists it proves her theory."
        a.turn(q)
        d="The plate was clear beforehand. The spot appeared within a few seconds."
        self.assertEqual(b.turn(d)[1]['route'],'repair')
        a.history[-1]=(q,"not delivered")
        self.assertEqual(a.turn(d)[1]['route'],'repair')
    def test_grammar_and_expiration(self):
        self.assertIsNone(glass_opening("A colleague tells me that a spot appeared on a glass plate only after he breathed upon it. She insists that proves his theory."))
        self.assertIsNone(glass_move("He has not tried a second plate. She takes the first result as sufficient.","detail","he"))
        self.assertIsNone(glass_move("I'll suggest that she separate the result from his explanation.","detail","she"))
        self.assertIsNone(glass_move("I'm not sure I can tell you more about that.","uncertain","he"))
        self.assertEqual(glass_move("The observation seems real enough. I don't know what it proves.","detail","he"),"observation")
