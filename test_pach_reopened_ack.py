import json,unittest
from pathlib import Path
from pach import Individual
from pach_reopened_ack import ReopenedAckVisit
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-reopened-ack/cases.json').read_text())
class ReopenedAckTest(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=ReopenedAckVisit(Individual(),name)
            rows=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='reopened_ack':
                    rows.append(t['ack_kind'])
                    self.assertEqual(v.history[-1],(q,r))
                    for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):
                        self.assertIs(t[k],False)
            expected=[]
            if name.endswith(('-see','-understand','-repeat','-double','-pivot','-bare')):
                expected.append('acknowledgment')
                if name.endswith(('-see','-understand','-repeat')):
                    expected.append('revision_reserved' if '-unknown-' in name else 'conditional_reassessment')
            self.assertEqual(rows,expected,name)
    def test_binding_tampering_and_actor(self):
        for target in ('ack','report','question','closure','actor'):
            a=ReopenedAckVisit(Individual(),'a')
            seq=CASES['0-report-see']
            for q in seq[:-1]:a.turn(q)
            ack,(receipt,(question,closed),topic,kind)=a._ack_bridge
            if target=='actor':a.visitor='b'
            else:
                ix={'ack':ack[1],'report':receipt[1],'question':question[1],'closure':closed[0][1]}[target]-1
                a.history[ix]=(a.history[ix][0],'A different delivered reply.')
            self.assertNotEqual(a.turn(seq[-1])[1]['route'],'reopened_ack',target)
    def test_cross_visit(self):
        a=ReopenedAckVisit(Individual(),'a'); b=ReopenedAckVisit(Individual(),'b')
        for q in CASES['0-report-see'][:-1]:a.turn(q)
        self.assertNotEqual(b.turn('Does that alter your opinion?')[1]['route'],'reopened_ack')
    def test_counter_and_unknown(self):
        for kind,expected in (('counter','strengthen my objection'),('unknown','no conclusion')):
            a=ReopenedAckVisit(Individual(),'a')
            for q in CASES[f'1-{kind}-see']:r,t=a.turn(q)
            self.assertIn(expected,r)
