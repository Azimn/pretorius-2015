import json,unittest
from pathlib import Path
from pach import Individual
from pach_conditional_revision import ConditionalRevisionVisit,revision_reply
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-conditional-revision/cases.json').read_text())
class RevisionTest(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=ConditionalRevisionVisit(Individual(),name)
            for q in turns:r,t=v.turn(q)
            positive=name.endswith(('-revise','-close'))
            self.assertEqual(t['route']=='conditional_revision',positive,name)
            if positive:
                self.assertEqual(v.history[-1],(q,r))
                for flag in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):
                    self.assertIs(t[flag],False)
                expected='unresolved_closure' if name.endswith('-close') else 'revision_reserved' if '-unknown-' in name or name=='2-doc-revise' else 'conditional_reassessment'
                self.assertEqual(t['revision_kind'],expected,name)
                self.assertEqual(t['finding_statement'],turns[-2])
    def test_actor_binding(self):
        model=Individual();a=ConditionalRevisionVisit(model,'a');b=ConditionalRevisionVisit(model,'b')
        for q in CASES['0-report-revise'][:-1]:a.turn(q)
        q=CASES['0-report-revise'][-1]
        self.assertNotEqual(b.turn(q)[1]['route'],'conditional_revision')
        a.history[-1]=(a.history[-1][0],'Wrong delivered reply.')
        self.assertNotEqual(a.turn(q)[1]['route'],'conditional_revision')
    def test_repeated_and_standalone(self):
        v=ConditionalRevisionVisit(Individual(),'a')
        for q in CASES['0-report-revise']:v.turn(q)
        self.assertNotEqual(v.turn(q)[1]['route'],'conditional_revision')
        self.assertIsNone(revision_reply(q,'other topic','reported_finding'))
