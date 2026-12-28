import json,unittest
from pathlib import Path
from pach import Individual
from pach_source_intent import SourceIntentVisit,source_intent
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-source-intent/cases.json').read_text())
class SourceIntentTest(unittest.TestCase):
    def test_matched(self):
        for name,seq in CASES.items():
            v=SourceIntentVisit(Individual(),name); rows=[]
            for q in seq:
                r,t=v.turn(q)
                if t['route'] in ('source_status','evidence_threshold'):
                    rows.append(t['route'])
                    for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):
                        self.assertIs(t[k],False)
                    self.assertEqual(t['claim_source'],'visitor_statement')
            expected=[] if any('-'+s in name for s in ('negative','unbound','testimony-2')) else ['source_status'] if name.endswith('-repeat') else ['source_status','evidence_threshold']
            self.assertEqual(rows,expected,name)
    def test_tamper(self):
        for target in ('assessment','report','closure','actor','source'):
            v=SourceIntentVisit(Individual(),'a'); seq=CASES['0-report-observation-0']
            for q in seq[:-2]:v.turn(q)
            receipt,(assessment,(report,(question,closed),topic,kind),ack)=v._source_status
            if target=='source':
                v.turn(seq[-2]);v.history[-1]=(seq[-2],'An altered reply.')
                self.assertNotEqual(v.turn(seq[-1])[1]['route'],'evidence_threshold');continue
            if target=='actor':v.visitor='b'
            else:
                ix={'assessment':assessment[1],'report':report[1],'closure':closed[0][1]}[target]-1
                v.history[ix]=(v.history[ix][0],'Different delivered reply.')
            self.assertNotEqual(v.turn(seq[-2])[1]['route'],'source_status')
    def test_grammar_guards(self):
        for q in ('Did I witness it yourself?', 'Did you see it yesterday?', 'Are you relying on Bob?', 'Is that verified? Do it.', 'Is that not confirmed?', 'Have you seen the garden?', 'Are you taking my word for it and Bob?', 'Did you see it yourself?!'):
            self.assertIsNone(source_intent(q),q)
