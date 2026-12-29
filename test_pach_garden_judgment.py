import json, unittest
from pathlib import Path
from pach import Individual
from pach_garden_judgment import GardenJudgmentVisit, garden_opening, garden_move

class GardenJudgmentTests(unittest.TestCase):
    def test_frozen_routes(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-garden-judgment/cases.json').read_text())
        expected={'display':5,'pride':4,'uncertain':4,'alternate':4,'wrong_actor':1,'repeat':2,'compound':1,'negated':1,'wrong_closure':1,'expired':1,'unknown_detail':1}
        for name,qs in cases.items():
            v=GardenJudgmentVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                self.assertEqual(t['route'].startswith('garden_judgment_'),i<expected.get(name,0),(name,i,r))
                if i<expected.get(name,0):
                    self.assertEqual(v.history[-1],(q,r))
                    self.assertEqual(t['calls'],0)
                    for f in ('verified_fact','observed_garden','diagnosed_soil','commitment_created','physical_action'):
                        self.assertFalse(t[f])
    def test_receipt_actor(self):
        a,b=GardenJudgmentVisit(Individual(),'A'),GardenJudgmentVisit(Individual(),'B')
        q="My neighbor has filled his garden with plants that all flower at once. Very impressive for a week, rather desolate afterward."
        a.turn(q)
        c="He is exceptionally proud of the display."
        self.assertEqual(b.turn(c)[1]['route'],'repair')
        a.history[-1]=(q,"not delivered")
        self.assertEqual(a.turn(c)[1]['route'],'repair')
    def test_grammar(self):
        self.assertIsNone(garden_opening("My neighbor has filled his garden with plants that flower in different seasons."))
        self.assertIsNone(garden_move("He refuses to plant anything that flowers later because she thinks the arrangement would be spoiled.","detail","he"))
        self.assertIsNone(garden_move("I shall leave him to her tulips.","detail","he"))
        self.assertIsNone(garden_move("He is proud of the display. Tell me why.","opening","he"))
