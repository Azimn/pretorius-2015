import unittest,json
from pathlib import Path
from pach import Individual
from pach_detail_judgment import DetailJudgmentVisit,detail_judgment

CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-27-detail-judgment/cases.json').read_text())

class DetailJudgmentTests(unittest.TestCase):
    def test_all_qualified_responses(self):
        for name,turns in CASES.items():
            if not name.startswith('positive'):continue
            with self.subTest(name=name):
                v=DetailJudgmentVisit(Individual(),name)
                for raw in turns[:-1]:r,t=v.turn(raw)
                self.assertEqual(t['route'],'claim_detail')
                prior=r; witnesses={k:t[k] for k in ('reported_source','visitor_claim','source_statement','detail_statement')}
                reply,t=v.turn(turns[-1])
                self.assertEqual(t['route'],'detail_judgment')
                self.assertEqual(t['basis_reply'],prior)
                for k,val in witnesses.items():self.assertEqual(t[k],val)
                self.assertEqual(t['judgment_kind'],'insufficient' if name.endswith(('-0','-1')) else 'further_evidence')
                self.assertEqual(v.history[-1],(turns[-1],reply))
                self.assertEqual(t['calls'],0)
                for k in ('verified_fact','document_inspected','independence_verified','durable_preference','commitment_created','assent_inferred'):
                    self.assertFalse(t[k])
                self.assertNotEqual(v.turn(turns[-1])[1]['route'],'detail_judgment')

    def test_unqualified_cases(self):
        for name,turns in CASES.items():
            if name.startswith('positive'):continue
            v=DetailJudgmentVisit(Individual(),name)
            for raw in turns:self.assertNotEqual(v.turn(raw)[1]['route'],'detail_judgment',name)

    def test_same_actor_binding(self):
        turns=CASES['positive-0-eye-0']
        v=DetailJudgmentVisit(Individual(),'one')
        for raw in turns[:-1]:v.turn(raw)
        v.visitor='two'
        self.assertNotEqual(v.turn(turns[-1])[1]['route'],'detail_judgment')

    def test_delivery_binding(self):
        turns=CASES['positive-0-eye-0']
        v=DetailJudgmentVisit(Individual(),'one')
        for raw in turns[:-1]:v.turn(raw)
        v.history[-1]=(turns[-2],'I have no opinion.')
        self.assertNotEqual(v.turn(turns[-1])[1]['route'],'detail_judgment')

    def test_pure_selector_needs_recognized_detail(self):
        q='Does that settle the matter?'; topic='discovery named for its sponsor'
        for source,detail in [('reported_hearsay','He saw the needle move.'),('reported_document','Both trials were recorded at the same temperature.'),('reported_eyewitness',None)]:
            self.assertIsNone(detail_judgment(q,topic,source,detail))
