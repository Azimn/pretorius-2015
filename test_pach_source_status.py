import json, unittest
from pathlib import Path
from pach import Individual
from pach_source_status import SourceStatusVisit,source_reply
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-source-status/cases.json').read_text())
class SourceStatusTest(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=SourceStatusVisit(Individual(),name); rows=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='source_status':
                    rows.append(r)
                    self.assertEqual(v.history[-1],(q,r))
                    for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):
                        self.assertIs(t[k],False)
                    self.assertEqual(t['claim_source'],'visitor_statement')
            self.assertEqual(len(rows),int(name.endswith(('-direct','-status','-basis','-duplicate'))),name)
    def test_tamper(self):
        for target in ('assessment','ack','report','question','closure','actor','restatement'):
            v=SourceStatusVisit(Individual(),'a')
            seq=CASES['0-report-repeat-direct' if target=='restatement' else '0-report-ack-direct']
            for q in seq[:-1]:v.turn(q)
            receipt,(assessment,(report,(question,closed),topic,kind),ack)=v._source_status
            if target=='actor':v.visitor='b'
            else:
                ix={'assessment':assessment[1],'ack':ack[1] if ack else 0,'report':report[1],'question':question[1],'closure':closed[0][1],'restatement':receipt[1]}[target]-1
                v.history[ix]=(v.history[ix][0],'A different delivered reply.')
            self.assertNotEqual(v.turn(seq[-1])[1]['route'],'source_status',target)
    def test_actor_scope(self):
        a=SourceStatusVisit(Individual(),'a');b=SourceStatusVisit(Individual(),'b')
        for q in CASES['0-report-direct-direct'][:-1]:a.turn(q)
        self.assertNotEqual(b.turn('Did you see that yourself?')[1]['route'],'source_status')
    def test_unresolved_is_not_evidence(self):
        self.assertNotEqual(source_reply('Is that actually established?','reported_finding'),source_reply('Is that actually established?','unresolved_inspection'))
        self.assertIsNone(source_reply('Did you see that yourself? Now fetch it.','reported_finding'))
