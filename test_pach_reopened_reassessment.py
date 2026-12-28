import json,unittest
from pathlib import Path
from pach import Individual
from pach_reopened_reassessment import ReopenedReassessmentVisit
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-reopened-reassessment/cases.json').read_text())
class ReassessmentTest(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=ReopenedReassessmentVisit(Individual(),name)
            rows=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='reopened_reassessment':
                    rows.append(t['revision_kind'])
                    self.assertEqual(v.history[-1],(q,r))
                    for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):
                        self.assertIs(t[k],False)
                    self.assertEqual(t['claim_source'],'visitor_statement')
            expected=['revision_reserved'] if '-unknown-' in name else ['conditional_reassessment'] if name.endswith(('-ask','-view','-repeat')) else []
            self.assertEqual(rows,expected,name)
    def test_source_and_actor(self):
        for target in ('report','question','closure','actor'):
            a=ReopenedReassessmentVisit(Individual(),'a')
            seq=CASES['0-report-ask']
            for q in seq[:-1]:a.turn(q)
            receipt,(question,closed),topic,kind=a._reassessment
            if target=='actor':a.visitor='b'
            else:
                ix={'report':receipt[1],'question':question[1],'closure':closed[0][1]}[target]-1
                a.history[ix]=(a.history[ix][0],'Different reply.')
            self.assertNotEqual(a.turn(seq[-1])[1]['route'],'reopened_reassessment',target)
    def test_counterfinding(self):
        a=ReopenedReassessmentVisit(Individual(),'a')
        for q in CASES['1-counter-ask']:r,t=a.turn(q)
        self.assertEqual(t['finding_kind'],'reported_counterfinding')
        self.assertIn('strengthen my objection',r)
    def test_no_cross_visit(self):
        a=ReopenedReassessmentVisit(Individual(),'a')
        b=ReopenedReassessmentVisit(Individual(),'b')
        for q in CASES['0-report-ask'][:-1]:a.turn(q)
        self.assertNotEqual(b.turn('Does that alter your opinion?')[1]['route'],'reopened_reassessment')
