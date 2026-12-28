import json,pathlib,unittest
from pach import Individual
from pach_testimony_release import TestimonyReleaseVisit,is_release
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-testimony-release/cases.json').read_text())
class TestimonyReleaseTests(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=TestimonyReleaseVisit(Individual(),name)
            traces=[v.turn(q)[1] for q in turns]
            hits=[t for t in traces if t['route']=='testimony_release']
            if not name.endswith('-positive'):self.assertFalse(hits,name)
            for t in hits:
                self.assertTrue(t['topic_released'])
                for k in ('verified_fact','question_resolved','opinion_changed','assent_inferred','world_state_changed','commitment_created'):
                    self.assertFalse(t[k],name)
                self.assertEqual(traces[-1]['route'],'opinion500')
    def test_release_one_use_and_actor_mutation(self):
        turns=CASES['0-relation-first-pair-positive']
        for mutate in ('actor','history',None):
            v=TestimonyReleaseVisit(Individual(),'a')
            for q in turns[:-2]:v.turn(q)
            if mutate=='actor':v.visitor='b'
            if mutate=='history':v.history[-1]=('unrelated','unrelated')
            self.assertEqual(v.turn(turns[-2])[1]['route']=='testimony_release',mutate is None)
            self.assertNotEqual(v.turn(turns[-2])[1]['route'],'testimony_release')
    def test_compositional_eligibility(self):
        self.assertTrue(is_release('Can we leave this inquiry open?'))
        for q in ('I would rather discuss this more.','If we can leave the question open.','She said "let us leave the question for now."','Let us leave the question for now. And you must agree.'):
            self.assertFalse(is_release(q))
