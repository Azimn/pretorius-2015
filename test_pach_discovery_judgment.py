import json,unittest
from pathlib import Path
from pach import Individual
from pach_discovery_judgment import DiscoveryJudgmentVisit,discovery_opening,discovery_move

class DiscoveryJudgmentTests(unittest.TestCase):
    def test_frozen_routes(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-discovery-judgment/cases.json').read_text())
        expected={'details':5,'observation':4,'uncertain':4,'alternate':4,'wrong_actor':1,'repeat':2,'compound':1,'negated':1,'expired':1,'closed':2,'unknown':1,'answer_after_detail':4}
        for name,qs in cases.items():
            v=DiscoveryJudgmentVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                self.assertEqual(t['route'].startswith('discovery_judgment_'),i<expected.get(name,0),(name,i,r))
                if i<expected.get(name,0):
                    self.assertEqual(v.history[-1],(q,r))
                    self.assertEqual(t['calls'],0)
                    for f in ('verified_fact','verified_motive','verified_discovery','independent_witnesses_verified','commitment_created','physical_action'):
                        self.assertFalse(t[f])
    def test_actor_binding(self):
        a,b=DiscoveryJudgmentVisit(Individual(),'A'),DiscoveryJudgmentVisit(Individual(),'B')
        q="A young woman in our laboratory has made a discovery which I suspect she values chiefly because it has annoyed her superior."
        d="Two other people have seen the effect, though they disagree about the explanation."
        a.turn(q)
        self.assertEqual(b.turn(d)[1]['route'],'repair')
        a.history[-1]=(q,"not delivered")
        self.assertEqual(a.turn(d)[1]['route'],'repair')
    def test_grammar_and_expiry(self):
        self.assertIsNone(discovery_opening("A young woman in our laboratory has made a discovery which I suspect he values chiefly because it has annoyed her superior."))
        self.assertIsNone(discovery_move("Her superior is rather more concerned with the young man's manner than with her result.","detail","she"))
        self.assertIsNone(discovery_move("The result may be valuable regardless of his reasons for pursuing it.","opening","she"))
        self.assertIsNone(discovery_move("I'm not sure I can tell you more about that.","uncertain","he"))
        self.assertIsNone(discovery_move("Two other people have seen the effect, though they disagree about the explanation.","witnesses","he"))
        self.assertEqual(discovery_move("The result may be valuable regardless of her reasons for pursuing it.","detail","she"),"value")
