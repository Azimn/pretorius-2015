import json,unittest
from pathlib import Path
from pach import Individual
from pach_evidence_intent import EvidenceIntentVisit,evidence_intent
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-evidence-intent/cases.json').read_text())
class EvidenceIntentTest(unittest.TestCase):
    def test_frozen(self):
        for name,seq in CASES.items():
            v=EvidenceIntentVisit(Individual(),name)
            found=[]
            for q in seq:
                r,t=v.turn(q)
                if t['route']=='evidence_threshold':
                    found.append(r)
                    for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved','test_performed'):
                        self.assertIs(t[k],False)
            self.assertEqual(len(found),int(any('-'+g in name for g in ('fresh','development','repeat'))),name)
    def test_bound_actor_and_tamper(self):
        for tamper in ('actor','status','report','closure'):
            v=EvidenceIntentVisit(Individual(),'a')
            seq=CASES['0-report-fresh-0']
            for q in seq[:-1]:v.turn(q)
            status,previous,(assessment,(report,(question,closed),topic,kind),ack)=v._threshold
            if tamper=='actor':v.visitor='b'
            else:
                ix={'status':status[1],'report':report[1],'closure':closed[0][1]}[tamper]-1
                v.history[ix]=(v.history[ix][0],'Different delivered reply.')
            self.assertNotEqual(v.turn(seq[-1])[1]['route'],'evidence_threshold',tamper)
    def test_compound_and_negation(self):
        for q in ('What would convince you? Do it.', 'What would not convince you?', 'What would convince your sponsor?', 'What evidence do you have?', 'What would you need to see in my garden?', 'What would convince you and me?', 'What would convince you?\n', 'What would convince you?!'):
            self.assertIsNone(evidence_intent(q),q)
