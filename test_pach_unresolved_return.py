import json,unittest
from pathlib import Path
from pach import Individual
from pach_unresolved_return import UnresolvedReturnVisit
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-unresolved-return/cases.json').read_text())
class ReturnTest(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=UnresolvedReturnVisit(Individual(),name); rows=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='unresolved_return':
                    rows.append(t['return_kind'])
                    self.assertEqual(v.history[-1],(q,r))
                    for flag in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):
                        self.assertIs(t[flag],False)
                    self.assertEqual(t['prior_finding_kind'],'unresolved_inspection')
            expected=['reopened_question','reopened_report'] if name.endswith(('-report','-counter','-transfer')) else ['reopened_question'] if name.endswith(('-reopen','-gap')) else []
            self.assertEqual(rows,expected,name)
    def test_actor_and_tamper(self):
        a,b=UnresolvedReturnVisit(Individual(),'a'),UnresolvedReturnVisit(Individual(),'b')
        turns=CASES['0-report']
        for q in turns[:-2]:a.turn(q)
        self.assertNotEqual(b.turn(turns[-2])[1]['route'],'unresolved_return')
        i=a._unresolved[0][1]-1
        a.history[i]=(a.history[i][0],'A different delivered reply.')
        self.assertNotEqual(a.turn(turns[-2])[1]['route'],'unresolved_return')
    def test_single_use(self):
        a=UnresolvedReturnVisit(Individual(),'a')
        for q in CASES['1-report']:a.turn(q)
        self.assertIsNone(a._unresolved)
        self.assertNotEqual(a.turn(CASES['1-report'][-2])[1]['route'],'unresolved_return')
    def test_no_new_observation(self):
        a=UnresolvedReturnVisit(Individual(),'a')
        for q in CASES['1-report'][:-1]:a.turn(q)
        r,t=a.turn('I could not determine whether it could register either result.')
        self.assertEqual(t['new_finding_kind'],'unresolved_inspection')
        self.assertFalse(t['question_resolved'])
    def test_source_tamper(self):
        a=UnresolvedReturnVisit(Individual(),'a')
        turns=CASES['0-report']
        for q in turns[:-2]:a.turn(q)
        i=a._unresolved[0][1]-2
        a.history[i]=(a.history[i][0],'A different inspection reply.')
        self.assertNotEqual(a.turn(turns[-2])[1]['route'],'unresolved_return')
    def test_unsubstantiated_not_unknown(self):
        from pach_conditional_revision import ConditionalRevisionVisit
        old=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-conditional-revision/cases.json').read_text())
        a=UnresolvedReturnVisit(Individual(),'a')
        for q in old['0-report-close']:a.turn(q)
        r,t=a.turn(CASES['0-report'][-2])
        self.assertEqual(t['prior_finding_kind'],'reported_finding')
        self.assertIn('unsubstantiated',r)
        self.assertFalse(t['question_resolved'])
