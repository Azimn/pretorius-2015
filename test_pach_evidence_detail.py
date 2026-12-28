import json,unittest
from pathlib import Path
from pach import Individual
from pach_evidence_detail import EvidenceDetailVisit,evidence_detail
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-evidence-detail/cases.json').read_text())
class EvidenceDetailTest(unittest.TestCase):
    def test_matched(self):
        for i in range(6):
            for kind,expected in [('report','reported_result'),('document','reported_document_content'),('inspection','reported_inspection'),('unrelated','ancillary_detail')]:
                v=EvidenceDetailVisit(Individual(),'a')
                for q in CASES[f'{i}-{kind}']:
                    r,t=v.turn(q)
                self.assertEqual(t['new_detail_kind'],expected)
                self.assertEqual(v.history[-1][1],r)
                for f in ('verified_fact','document_inspected','independence_verified','commitment_created','evidence_received','opinion_changed','world_state_changed'):
                    self.assertIs(t[f],False)
    def test_negative_and_expiry(self):
        for i in range(6):
            for k in ('quoted','question','compound','expired','repeat','no-judgment'):
                v=EvidenceDetailVisit(Individual(),'a')
                for q in CASES[f'{i}-{k}']:
                    r,t=v.turn(q)
                self.assertNotEqual(t['route'],'evidence_detail')
    def test_actor_and_history(self):
        s=Individual();a=EvidenceDetailVisit(s,'a');b=EvidenceDetailVisit(s,'b')
        for q in CASES['0-report'][:-1]:a.turn(q)
        q=CASES['0-report'][-1]
        self.assertNotEqual(b.turn(q)[1]['route'],'evidence_detail')
        a.history[-1]=('What further proof would you require?','impostor')
        self.assertNotEqual(a.turn(q)[1]['route'],'evidence_detail')
    def test_source_and_topic(self):
        q=CASES['0-report'][-1]
        self.assertIsNone(evidence_detail(q,'perfectly obedient experiment'))
        self.assertIsNone(evidence_detail('He did not interpret the deflection as evidence of a current.','discovery named for its sponsor'))
