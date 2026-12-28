import json,unittest
from pathlib import Path
from pach import Individual
from pach_source_correction import SourceCorrectionVisit
from pach_report_revision import ReportRevisionVisit,correction_result

CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-report-revision/cases.json').read_text())
class ReportRevisionTests(unittest.TestCase):
    def test_positive_and_negative(self):
        count=0
        for name,seq in CASES.items():
            a,b=SourceCorrectionVisit(Individual(),name),ReportRevisionVisit(Individual(),name)
            changed=[]
            for q in seq:
                x,t=a.turn(q);y,u=b.turn(q)
                t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                if (x,t)==(y,u):continue
                changed.append(u['route'])
                self.assertEqual(t['route'],'repair')
                self.assertEqual(b.history[-1],(q,y))
                self.assertNotEqual(u['prior_finding_kind'],u['finding_kind'])
                self.assertEqual(b.history[u['prior_report_turn']-1][0],u['prior_finding_statement'])
                self.assertEqual(u['claim_source'],'visitor_statement')
                self.assertFalse(any(u[k] for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved')))
            if '-positive-' in name:
                self.assertEqual(changed,['report_revision','corrected_assessment','corrected_source'],name);count+=1
            else:self.assertEqual(changed,[],name)
        self.assertEqual(count,108)
    def test_tamper_origin(self):
        for stage in ('assessment','source','threshold'):
            for target in ('actor','anchor','report','closure'):
                seq=CASES[f'0-report-{stage}-positive-counter']
                v=ReportRevisionVisit(Individual(),'v')
                for q in seq[:-4]:v.turn(q)
                if stage=='assessment':
                    anchor,view=v._source_status
                elif stage=='source':
                    anchor,_,view=v._threshold
                else:
                    _,anchor,_,_,view=v._after_threshold
                report,(_,closed),_,_=view[1]
                if target=='actor':v.visitor='stranger'
                else:
                    n={'anchor':anchor[1],'report':report[1],'closure':closed[0][1]}[target]-1
                    v.history[n]=(v.history[n][0],'altered reply')
                self.assertNotEqual(v.turn(seq[-4])[1]['route'],'report_revision')
    def test_tamper_correction_and_assessment(self):
        seq=CASES['0-report-threshold-positive-counter']
        for n,route in ((-3,'corrected_assessment'),(-2,'corrected_source')):
            v=ReportRevisionVisit(Individual(),'v')
            for q in seq[:n]:v.turn(q)
            v.history[-1]=(v.history[-1][0],'altered reply')
            self.assertNotEqual(v.turn(seq[n])[1]['route'],route)
    def test_no_repeated_correction_without_fresh_binding(self):
        seq=CASES['0-report-threshold-positive-counter']
        v=ReportRevisionVisit(Individual(),'v')
        for q in seq[:-3]:v.turn(q)
        self.assertNotEqual(v.turn(seq[-4])[1]['route'],'report_revision')
        self.assertNotEqual(v.turn(seq[-3])[1]['route'],'corrected_assessment')
