import json,pathlib,unittest
from pach import Individual
from pach_two_axis_testimony import TwoAxisTestimonyVisit
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-two-axis-testimony/cases.json').read_text())
class TwoAxisTests(unittest.TestCase):
    def visit(self,turns):
        v=TwoAxisTestimonyVisit(Individual(),'actor')
        for q in turns:v.turn(q)
        return v
    def test_two_orders(self):
        for order in ('relation-first','basis-first'):
            for i in range(6):
                turns=CASES[f'{i}-report-assessment-positive-{order}']
                v=self.visit(turns[:-3])
                _,t=v.turn(turns[-3]);self.assertEqual(t['route'],'two_axis_testimony')
                self.assertEqual(t['sequence'],order.replace('-','_'))
                self.assertNotEqual(t['relation_turn'],t['basis_turn'])
                _,t=v.turn(turns[-2]);self.assertEqual(t['route'],'two_axis_verification')
                self.assertFalse(t['verified_fact']);self.assertFalse(t['question_resolved'])
                self.assertNotEqual(v.turn(turns[-2])[1]['route'],'two_axis_verification')
    def test_expiry_quote_repeat_fresh(self):
        for k in ('quote','switch','repeat','fresh'):
            v=TwoAxisTestimonyVisit(Individual(),'actor')
            for q in CASES['0-report-assessment-negative-'+k]:
                self.assertFalse(v.turn(q)[1]['route'].startswith('two_axis'))
    def test_mutated_history(self):
        turns=CASES['0-report-assessment-positive-relation-first']
        v=self.visit(turns[:-2]);v.history[-2]=('unrelated','unrelated')
        self.assertNotEqual(v.turn(turns[-2])[1]['route'],'two_axis_verification')
    def test_actor_change(self):
        turns=CASES['0-report-assessment-positive-relation-first']
        v=self.visit(turns[:-3]);v.visitor='other'
        self.assertNotEqual(v.turn(turns[-3])[1]['route'],'two_axis_testimony')
