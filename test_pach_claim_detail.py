import unittest,json
from pathlib import Path
from pach import Individual
from pach_claim_detail import ClaimDetailVisit,claim_detail
from pach_claim_source import ClaimSourceVisit

CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-27-claim-detail/cases.json').read_text())

class ClaimDetailTests(unittest.TestCase):
    def test_positive_routes_and_provenance(self):
        for name,turns in CASES.items():
            if not name.startswith('positive'):continue
            with self.subTest(name=name):
                v=ClaimDetailVisit(Individual(),name)
                for raw in turns[:-1]: r,t=v.turn(raw)
                self.assertEqual(t['route'],'claim_source')
                source,claim=t['reported_source'],t['visitor_claim']
                prior=r
                reply,t=v.turn(turns[-1])
                self.assertEqual(t['route'],'claim_detail')
                self.assertEqual(t['reported_source'],source)
                self.assertEqual(t['visitor_claim'],claim)
                self.assertEqual(t['basis_reply'],prior)
                self.assertEqual(t['source_statement'],turns[-2])
                self.assertEqual(t['detail_statement'],turns[-1])
                self.assertEqual(v.history[-1],(turns[-1],reply))
                self.assertEqual(t['calls'],0)
                for k in ('verified_fact','document_inspected','independence_verified','durable_preference','commitment_created','assent_inferred'):
                    self.assertFalse(t[k])
                self.assertNotEqual(v.turn(turns[-1])[1]['route'],'claim_detail')

    def test_adverse_controls(self):
        for name,turns in CASES.items():
            if name.startswith('positive'):continue
            with self.subTest(name=name):
                v=ClaimDetailVisit(Individual(),name)
                for raw in turns:self.assertNotEqual(v.turn(raw)[1]['route'],'claim_detail')

    def test_actor_boundary(self):
        turns=CASES['positive-0-0-eye']
        v=ClaimDetailVisit(Individual(),'one')
        for raw in turns[:-1]:v.turn(raw)
        v.visitor='two'
        self.assertNotEqual(v.turn(turns[-1])[1]['route'],'claim_detail')

    def test_unproduced_question_boundary(self):
        turns=CASES['positive-0-0-eye']
        v=ClaimDetailVisit(Individual(),'one')
        for raw in turns[:-1]:v.turn(raw)
        v.history[-1]=(turns[-2],'I never asked that.')
        self.assertNotEqual(v.turn(turns[-1])[1]['route'],'claim_detail')

    def test_unsupported_sources_guard(self):
        topic='discovery named for its sponsor'
        for source in ('source_unknown','reported_hearsay',None):
            self.assertIsNone(claim_detail('He saw the needle move.',topic,source))
        for raw in ('He did not see the needle move.','He might have seen the needle move.','Did he see the needle move?','"He saw the needle move."','He saw the needle move; the lamp exploded.'):
            self.assertIsNone(claim_detail(raw,topic,'reported_eyewitness'))
