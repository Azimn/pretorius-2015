import json, pathlib, unittest
from pach import Individual
from pach_observation_dispute import ObservationDisputeVisit, dispute

CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-observation-dispute/cases.json').read_text())
class ObservationDisputeTests(unittest.TestCase):
    def arm(self,stem):
        v=ObservationDisputeVisit(Individual(),'visitor')
        for q in stem:v.turn(q)
        return v
    def test_each_kind(self):
        for k,kind in enumerate(('reported_interpretation','reported_interpretation','reported_observation','reported_observation','reported_unknown','reported_unknown')):
            turns=CASES[f'0-report-assessment-positive-{k}']
            v=self.arm(turns[:-3])
            r,t=v.turn(turns[-3])
            self.assertEqual(t['dispute_basis'],kind)
            self.assertFalse(t['verified_fact'])
            r,t=v.turn(turns[-2]);self.assertEqual(t['route'],'dispute_basis_verification')
            self.assertFalse(t['question_resolved'])
            self.assertNotEqual(v.turn(turns[-2])[1]['route'],'dispute_basis_verification')
    def test_invalid_forms(self):
        for k in range(5):
            turns=CASES[f'0-report-assessment-negative-{k}']
            self.assertIsNone(dispute(turns[-2]))
            self.assertNotEqual(self.arm(turns[:-2]).turn(turns[-2])[1]['route'],'dispute_basis')
    def test_expiry_and_new_actor(self):
        for mode in ('expired','fresh'):
            v=self.arm(CASES[f'0-report-assessment-{mode}'][:-2])
            self.assertNotEqual(v.turn('The observations themselves differ.')[1]['route'],'dispute_basis')
    def test_replaced_history(self):
        v=self.arm(CASES['0-report-assessment-positive-0'][:-3])
        v.history[-1]=('Other question','Other answer')
        self.assertNotEqual(v.turn('The observations themselves differ.')[1]['route'],'dispute_basis')
