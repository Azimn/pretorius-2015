import json,pathlib,unittest
from pach import Individual
from pach_criteria_verification import CriteriaVerificationVisit
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-criteria-verification/cases.json').read_text())
class TestCriteriaVerification(unittest.TestCase):
    def test_matched_and_negative(self):
        n=0
        for name,turns in CASES.items():
            v=CriteriaVerificationVisit(Individual(),name);topic=None;hits=0
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='reopened_testimony_threshold':
                    topic=t['topic']
                if t['route']=='criteria_then_verification':
                    self.assertEqual(topic,t['topic'])
                    self.assertTrue(all(not t[k] for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred','test_performed')))
                    self.assertEqual(t['criteria_turn'],len(v.history)-1)
                    hits+=1
            if not name.endswith('-two-topic'):self.assertEqual(hits,0,name)
            else:self.assertLessEqual(hits,2)
            n+=hits
        self.assertEqual(n,20)
    def test_receipt_invalidates(self):
        turns=CASES['0-relation-first-two-topic'];i=turns.index('What would count as proof?')
        for change in ('actor','criteria','reentry','release','gap',None):
            v=CriteriaVerificationVisit(Individual(),'a')
            for q in turns[:i+1]:v.turn(q)
            t,rec=v._criteria_then_status
            reentry,pending,_=rec
            close,slot,r,b,chain,gaps=pending
            if change=='actor':v.visitor='b'
            elif change:
                index={'criteria':t[1],'reentry':reentry[1],'release':close[1],'gap':gaps[-1][1]}[change]
                v.history[index-1]=('altered','altered')
            self.assertEqual(v.turn(turns[i+1])[1]['route']=='criteria_then_verification',change is None)
