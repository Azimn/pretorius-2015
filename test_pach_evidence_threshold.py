import json, unittest
from pathlib import Path
from pach import Individual
from pach_evidence_threshold import EvidenceThresholdVisit,threshold_reply,_CRITERIA
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-evidence-threshold/cases.json').read_text())
class EvidenceThresholdTest(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=EvidenceThresholdVisit(Individual(),name);rows=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='evidence_threshold':
                    rows.append(r)
                    self.assertEqual(v.history[-1],(q,r))
                    for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved','test_performed'):
                        self.assertIs(t[k],False)
                    self.assertEqual(t['claim_source'],'visitor_statement')
            self.assertEqual(len(rows),int(name.endswith(('-proof','-test','-settle','-repeat'))),name)
    def test_tamper(self):
        for target in ('status','assessment','ack','report','question','closure','actor','restatement'):
            v=EvidenceThresholdVisit(Individual(),'a')
            seq=CASES['0-report-repeat-proof' if target=='restatement' else '0-report-ack-proof']
            for q in seq[:-1]:v.turn(q)
            status,previous,(assessment,(report,(question,closed),topic,kind),ack)=v._threshold
            if target=='actor':v.visitor='b'
            else:
                ix={'assessment':assessment[1],'ack':ack[1] if ack else 0,'report':report[1],'question':question[1],'closure':closed[0][1],'restatement':previous[1],'status':status[1]}[target]-1
                v.history[ix]=(v.history[ix][0],'A different delivered reply.')
            self.assertNotEqual(v.turn(seq[-1])[1]['route'],'evidence_threshold',target)
    def test_actor_scope(self):
        a=EvidenceThresholdVisit(Individual(),'a');b=EvidenceThresholdVisit(Individual(),'b')
        for q in CASES['0-report-direct-proof'][:-1]:a.turn(q)
        self.assertNotEqual(b.turn('What would count as proof?')[1]['route'],'evidence_threshold')
    def test_missing_observation(self):
        for topic in _CRITERIA:
            a=threshold_reply('What would count as proof?',topic,'reported_finding')
            b=threshold_reply('What would count as proof?',topic,'unresolved_inspection')
            self.assertNotEqual(a,b)
            self.assertIsNone(threshold_reply('What would count as proof?',topic,'unverified_other'))
            self.assertIsNone(threshold_reply('What would count as proof? Fetch it.',topic,'reported_finding'))
