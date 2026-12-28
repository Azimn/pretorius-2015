import unittest,json,pathlib
from pach import Individual
from pach_axis_correction import AxisCorrectionVisit,parse_correction
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-axis-correction/cases.json').read_text())
class AxisCorrectionTests(unittest.TestCase):
    def test_matched_cases(self):
        for name,turns in CASES.items():
            v=AxisCorrectionVisit(Individual(),name)
            traces=[v.turn(q)[1] for q in turns]
            selected=[t for t in traces if t['route'].startswith('axis_correction')]
            self.assertEqual(len(selected),2 if name.endswith('-positive') else 0,name)
            for t in selected:
                self.assertFalse(t['verified_fact'])
                self.assertFalse(t['opinion_changed'])
                self.assertFalse(t['independence_verified'])
                self.assertFalse(t['question_resolved'])
                if t['corrected_axis']=='relation':self.assertEqual(t['prior_basis'],t['dispute_basis'])
                else:self.assertEqual(t['prior_relation'],t['source_relation'])
    def test_expired_actor_or_modified_reply(self):
        turns=CASES['0-relation-first-0-positive']
        for mutation in ('actor','reply'):
            v=AxisCorrectionVisit(Individual(),'a')
            for q in turns[:-3]:v.turn(q)
            if mutation=='actor':v.visitor='b'
            else:v.history[-1]=(v.history[-1][0],'unrelated')
            self.assertNotEqual(v.turn(turns[-3])[1]['route'],'axis_correction')
    def test_negated_compound_and_quote(self):
        for q in ('Actually, the witnesses did not make separate observations.','Actually, the witnesses made separate observations. And the observations themselves differ.','He said "Actually, the witnesses made separate observations."'):
            self.assertIsNone(parse_correction(q))
