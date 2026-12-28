import json,pathlib,unittest
from pach import Individual
from pach_reopened_testimony import ReopenedTestimonyVisit
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-reopened-testimony/cases.json').read_text())
class ReopenTests(unittest.TestCase):
    def test_matched(self):
        n=0
        for name,turns in CASES.items():
            v=ReopenedTestimonyVisit(Individual(),name);state=None;hits=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='testimony_reentry':state=t['source_relation'],t['dispute_basis'],t['topic']
                if t['route'].startswith('reopened_testimony_'):
                    self.assertEqual(state,(t['source_relation'],t['dispute_basis'],t['topic']))
                    self.assertTrue(all(not t[k] for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred','test_performed')))
                    hits.append(t['route'])
            self.assertLessEqual(len(hits),2)
            if not name.endswith(('-verify','-threshold','-repeat')):self.assertFalse(hits,name)
            if name.endswith('-repeat'):self.assertLessEqual(len(hits),1)
            n+=len(hits)
        self.assertEqual(n,120)
    def test_receipt_mutation(self):
        turns=CASES['0-relation-first-corrected-verify']
        for change in ('actor','reentry','release','gap','correction','verify',None):
            v=ReopenedTestimonyVisit(Individual(),'a')
            for q in turns[:-2]:v.turn(q)
            self.assertIsNotNone(v._reopened_testimony)
            rec,pending,ver=v._reopened_testimony
            close,slot,r,b,chain,gaps=pending
            if change=='actor':v.visitor='b'
            elif change:i={'reentry':rec[1],'release':close[1],'gap':gaps[-1][1],'correction':chain[0][1],'verify':ver[1]}[change];v.history[i-1]=('altered','altered')
            self.assertEqual(v.turn(turns[-2])[1]['route']=='reopened_testimony_threshold',change is None)
