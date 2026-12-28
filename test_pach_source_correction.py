import unittest,json
from pathlib import Path
from pach import Individual
from pach_source_correction import SourceCorrectionVisit
from pach_source_intent import SourceIntentVisit
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-source-correction/cases.json').read_text())
class SourceCorrectionTests(unittest.TestCase):
    def test_binding_and_negative_controls(self):
        for name,seq in CASES.items():
            a,b=SourceIntentVisit(Individual(),name),SourceCorrectionVisit(Individual(),name)
            for i,q in enumerate(seq):
                x,t=a.turn(q);y,u=b.turn(q)
                t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                if x==y and t==u: continue
                self.assertTrue('-positive-' in name or '-mixed-' in name,name)
                self.assertIn((t['route'],u['route']),(('correction_repair','source_status'),('repair','evidence_threshold')))
                self.assertEqual(b.history[-1],(q,y))
                self.assertEqual(u['claim_source'],'visitor_statement')
                for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):self.assertFalse(u[k])
    def test_tampering(self):
        for target in ('assessment','report','closure','actor','source'):
            v=SourceCorrectionVisit(Individual(),'v')
            seq=CASES['0-report-positive-0']
            for q in seq[:-3]:v.turn(q)
            receipt,(assessment,(report,(question,closed),topic,kind),ack)=v._source_status
            if target=='source':
                self.assertEqual(v.turn(seq[-3])[1]['route'],'source_status')
                v.history[-1]=(seq[-3],'Different reply.')
                self.assertNotEqual(v.turn(seq[-2])[1]['route'],'evidence_threshold');continue
            if target=='actor':v.visitor='other'
            else:
                n={'assessment':assessment[1],'report':report[1],'closure':closed[0][1]}[target]-1
                v.history[n]=(v.history[n][0],'Different reply.')
            self.assertNotEqual(v.turn(seq[-3])[1]['route'],'source_status')
    def test_refuse_direct_correction_override(self):
        v=SourceCorrectionVisit(Individual(),'v')
        self.assertFalse(v._eligible_source_route('Are you relying on what I told you?',{'route':'correction_repair','correction':{'visitor_report':'something','direct_request':True}}))
