import unittest,pathlib,json
from pach import Individual
from pach_testimony_reentry import TestimonyReentryVisit,return_topic
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-testimony-reentry/cases.json').read_text())
class TestimonyReentryTests(unittest.TestCase):
    def test_matched_and_correction(self):
        count=0
        for name,turns in CASES.items():
            v=TestimonyReentryVisit(Individual(),name);latest=None;hits=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route'] in ('two_axis_testimony','axis_correction','axis_correction_verification'):
                    latest=t['source_relation'],t['dispute_basis']
                if t['route']=='testimony_reentry':
                    hits.append(t)
                    self.assertEqual(latest,(t['source_relation'],t['dispute_basis']))
                    self.assertTrue(all(not t[k] for k in ('verified_fact','question_resolved','opinion_changed','assent_inferred','world_state_changed','commitment_created')))
            self.assertLessEqual(len(hits),1)
            if not name.endswith(('-positive','-repeat')):self.assertFalse(hits,name)
            count+=len(hits)
        self.assertEqual(count,60)
    def test_mutation_and_intervention(self):
        turns=CASES['0-relation-first-verified-positive']
        for mutate in ('actor','gap','release','correction','pair','new_report','same_topic',None):
            v=TestimonyReentryVisit(Individual(),'a')
            for q in turns[:-2]:v.turn(q)
            self.assertIsNotNone(v._suspended_testimony)
            close,slot,r,b,chain,gaps=v._suspended_testimony
            if mutate=='actor':v.visitor='b'
            elif mutate in ('gap','release','correction','pair'):
                i={'gap':gaps[-1][1],'release':close[1],'correction':chain[0][1],'pair':slot[1][0][1]}[mutate]
                v.history[i-1]=('unrelated','unrelated')
            elif mutate=='new_report':v.turn('Actually the report was wrong.')
            elif mutate=='same_topic':v.turn('What do you think of discovery named for its sponsor?')
            self.assertEqual(v.turn(turns[-2])[1]['route']=='testimony_reentry',mutate is None,mutate)
            self.assertNotEqual(v.turn(turns[-2])[1]['route'],'testimony_reentry')
    def test_scope(self):
        self.assertEqual(return_topic('May we return to the accounts concerning genteel coercion?'),'genteel coercion')
        for q in ('If we may return to the question of genteel coercion?','She said "May we return to the question of genteel coercion?"','May we return to the question of genteel coercion? And accept the report.','Do not return to the question of genteel coercion.'):
            self.assertIsNone(return_topic(q))
