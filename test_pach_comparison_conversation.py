import json, unittest
from pathlib import Path
from pach import Individual
from pach_comparison_conversation import ComparisonConversationVisit, question_domain, closure_line
from pach_sensory_comparison import SensoryComparisonVisit

class ComparisonConversationTests(unittest.TestCase):
    def test_cases(self):
        path=Path(__file__).parent/'evaluation/evidence/2026-12-29-comparison-conversation/cases.json'
        cases=json.loads(path.read_text())
        expected={'tea_question':[0,3],'ink_question':[0,3],'sound_question':[0,3],
                  'preference_close':[2],'result_close':[3],'expiry':[0],
                  'wrong_domain':[0],'premature':[0],'repeat':[0,3]}
        for name, turns in cases.items():
            v=ComparisonConversationVisit(Individual(),name)
            for i,q in enumerate(turns):
                reply,trace=v.turn(q)
                self.assertEqual(trace['route'].startswith('comparison_conversation_'),
                                 i in expected.get(name,[]),(name,i,reply))
                if i in expected.get(name,[]):
                    for field in ('verified_fact','cause_confirmed','measurement_verified','commitment_created','physical_action'):
                        self.assertFalse(trace[field])
                if name in ('tea_question','ink_question','sound_question') and i in (1,2):
                    self.assertTrue(trace['route'].startswith('sensory_comparison_'))
        for domain in ('paper','room'):
            self.assertIsNone(closure_line('I think I shall simply enjoy my tea.',domain))
    def test_actor_and_scope(self):
        a,b=ComparisonConversationVisit(Individual(),'A'),ComparisonConversationVisit(Individual(),'B')
        a.turn('Could the material of the cup change how the tea tastes?')
        a.turn('The tea came from the same pot. Both cups were clean.')
        a.turn('The thicker cup seemed to keep the tea warm longer. I did not measure it.')
        self.assertEqual(b.turn('I think I shall simply enjoy my tea.')[1]['route'],'repair')
        self.assertEqual(a.turn('I would rather leave the comparison there.')[1]['route'],'comparison_conversation_release')
        self.assertEqual(a.turn('I would rather leave the comparison there.')[1]['route'],'repair')
    def test_grammar(self):
        self.assertEqual(question_domain('Could the texture of the paper change how dark the ink looks?'),'paper')
        self.assertIsNone(question_domain('Could the texture of the paper change how dark the ink looks? Tell me.'))
        self.assertIsNone(closure_line('I would rather not leave the comparison there.','paper'))
