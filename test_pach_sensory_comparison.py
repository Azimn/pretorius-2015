import unittest,json
from pathlib import Path
from pach import Individual
from pach_privacy_closure import PrivacyClosureVisit
from pach_sensory_comparison import SensoryComparisonVisit,comparison_move

class SensoryComparisonTests(unittest.TestCase):
    def test_frozen(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-sensory-comparison/cases.json').read_text())
        positive={'tea_report':3,'tea_preference':3,'ink_report':3,'sound_report':3,
                  'preference_ink':2,'preference_sound':2,'wrong_report':1,'expiry':1}
        for name,turns in cases.items():
            a,b=PrivacyClosureVisit(Individual(),name),SensoryComparisonVisit(Individual(),name)
            for i,q in enumerate(turns):
                x,t=a.turn(q);y,u=b.turn(q)
                if i<positive.get(name,0):
                    self.assertTrue(u['route'].startswith('sensory_comparison_'))
                    for field in ('verified_fact','cause_confirmed','measurement_verified','commitment_created','physical_action'):
                        self.assertFalse(u[field])
                else:
                    self.assertFalse(u['route'].startswith('sensory_comparison_'))
                    if name not in ('wrong_report','expiry'):
                        t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                        self.assertEqual((x,t),(y,u),(name,i))
    def test_actor_and_wrong_stage(self):
        a,b=SensoryComparisonVisit(Individual(),'A'),SensoryComparisonVisit(Individual(),'B')
        a.turn('I have heard that tea tastes different in a china cup than in an earthenware one. I cannot decide.')
        self.assertEqual(b.turn('The tea came from the same pot. Both cups were clean.')[1]['route'],'repair')
        self.assertEqual(a.turn('The thicker cup seemed to keep the tea warm longer. I did not measure it.')[1]['route'],'repair')
        self.assertEqual(a.turn('The tea came from the same pot. Both cups were clean.')[1]['route'],'repair')
    def test_domain_guards(self):
        self.assertIsNone(comparison_move('The same person spoke. Both rooms were quiet.','cup','opening'))
        self.assertIsNone(comparison_move('The ink seemed darker on the rough paper. I did not measure it.','paper','opening'))
