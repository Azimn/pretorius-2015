import json,unittest
from pathlib import Path
from pach import Individual
from pach_inspection_followup import InspectionFollowupVisit,inspection_result
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-inspection-followup/cases.json').read_text())
class InspectionFollowupTest(unittest.TestCase):
    def test_findings(self):
        for i in range(6):
            for case,kind in [('report','reported_finding'),('negative','reported_counterfinding'),
                              ('unknown','unresolved_inspection'),('doc','incomplete_document' if i==2 else 'reported_document_finding')]:
                v=InspectionFollowupVisit(Individual(),'a')
                for q in CASES[f'{i}-{case}']:r,t=v.turn(q)
                self.assertEqual(t['finding_kind'],kind)
                self.assertEqual(v.history[-1][1],r)
                for flag in ('verified_fact','document_inspected','independence_verified','commitment_created','evidence_received','opinion_changed','world_state_changed','assent_inferred'):
                    self.assertIs(t[flag],False)
    def test_non_findings_and_expiry(self):
        for i in range(6):
            for k in ('quoted','question','compound','third','expired','repeat','other-topic','ancillary'):
                v=InspectionFollowupVisit(Individual(),'a')
                for q in CASES[f'{i}-{k}']:r,t=v.turn(q)
                self.assertNotEqual(t['route'],'inspection_followup',f'{i}-{k}')
    def test_actor_history(self):
        shared=Individual();a=InspectionFollowupVisit(shared,'a');b=InspectionFollowupVisit(shared,'b')
        for q in CASES['0-report'][:-1]:a.turn(q)
        q=CASES['0-report'][-1]
        self.assertNotEqual(b.turn(q)[1]['route'],'inspection_followup')
        a.history[-1]=('I examined his dated notes myself.','False question')
        self.assertNotEqual(a.turn(q)[1]['route'],'inspection_followup')
    def test_missing_context(self):
        v=InspectionFollowupVisit(Individual(),'a')
        self.assertNotEqual(v.turn(CASES['0-report'][-1])[1]['route'],'inspection_followup')
        self.assertIsNone(inspection_result(CASES['0-report'][-1],'perfectly obedient experiment'))
